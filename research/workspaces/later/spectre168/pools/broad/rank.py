"""Fit a masked-evidence listwise model and decide admissions on grouped development panels."""
from pathlib import Path
import argparse
import json
import numpy as np
from scipy.optimize import minimize
from scipy.special import logsumexp,softmax
from common162 import cases,identity,read,read_orders,save,sha,write_orders
from build import HERE as POOLS,SPECS
from features import HERE
from grade162 import official, official_metric
from functools import lru_cache

ARMS=('incumbent','full','leader_protected','two_admissions','wide_only')
FITS=('physics','physical_and_sources')
COLUMNS=('forward_rank_quality','measured_rank_quality','weakest_rank_quality','positive_minus_sideband',
         'rare_product','recurrent_product','raw_explained','diagnostic_count','outsider_offset','water_rare')
WATER={'[M-H2O+H]+','[M-2H2O+H]+','[M-H2O-H]-'}


def std(v):
    return np.clip((v-np.median(v))/max(float(np.std(v)),.04),-5.,5.)


def arrays(z,water):
    rank=z['rank'].copy();rank[rank==0]=1001
    n=len(rank);r_f=np.minimum(rank[:,0],rank[:,2]);r_m=rank[:,4]
    quality_f=np.log(1002/(1+r_f));quality_m=np.log(1002/(1+r_m))
    outside=z['head_rank']==0
    best=rank.min(1)
    baseline=-np.log(np.maximum(1,z['head_rank']))
    # Preserve R167's within-head prior. New proposals start behind slot 25 and are regularized by CID support.
    baseline[outside]=-np.log(26.)-.45*np.log(np.maximum(1,best[outside]))
    p=z['x']
    physical=np.stack([std(p[:,j]) for j in range(5)],axis=1)
    design=np.column_stack([quality_f,quality_m,np.minimum(quality_f,quality_m),physical,outside,physical[:,1]*water])
    return baseline,design


def load_panel(tag,work,training=False):
    if training and tag not in ('AP','AQ'):raise ValueError('Only AP and AQ are eligible for fitting')
    qs=cases(work/'masked.parquet');p=HERE/tag;manifest=read(p/'manifest.json')
    truth=read(work/'answers.json') if training else None
    result={}
    for q,rows in sorted(qs.items()):
        path=p/(q+'.npz')
        if sha(path)!=manifest['queries'][q]['sha256']:raise ValueError('Feature hash mismatch')
        with np.load(path) as z:
            water=any(r['adduct'] in WATER for r in rows);prior,x=arrays(z,water);sm=z['sm'];aug=z['augmented'];keys=z['key']
        target=np.zeros(len(sm),bool)
        if truth is not None:
            g=truth[q];correct={identity(s) for s in g['smiles']}
            for i in np.flatnonzero(keys==g['key']):target[i]=identity(str(sm[i])) in correct
        result[q]=dict(prior=prior,x=x,sm=sm,aug=aug,keys=keys,target=target,water=water)
    return result


def fit(records,exclude=()):
    result={}
    for kind in FITS:
        use=np.arange(len(COLUMNS)) if kind=='physical_and_sources' else np.arange(3,len(COLUMNS))
        examples=[]
        for rec in records:
            keep=~np.isin(rec['keys'],list(exclude)) if len(exclude) else np.ones(len(rec['keys']),bool)
            mask=rec['target'][keep]
            if mask.any():examples.append((rec['prior'][keep],rec['x'][keep][:,use],mask))
        if not examples:raise ValueError('No reachable development molecules')
        ridge=.18
        def objective(w):
            l=.5*ridge*np.dot(w,w);grad=ridge*w
            for prior,x,pos in examples:
                v=prior+x@w;vv=v[pos]
                l+=(logsumexp(v)-logsumexp(vv))/len(examples);grad+=(softmax(v)@x-softmax(vv)@x[pos])/len(examples)
            return l,grad
        opt=minimize(objective,np.zeros(len(use)),method='L-BFGS-B',jac=True)
        if not opt.success:raise ValueError(opt.message)
        coeff=np.zeros(len(COLUMNS));coeff[use]=opt.x
        result[kind]=dict(coef=coeff.tolist(),reachable_train_queries=len(examples))
    return result


def orders(rec,theta):
    p=rec['prior'];score=p+rec['x']@theta;n=len(score);ix=np.argsort(-score,kind='stable');inc=np.arange(25)
    def admit(only_beyond):
        # All previously correct firsts are retained by construction in either admission-only policy.
        v=inc.copy();new=ix[(ix>=25) & (~rec['aug'][ix] if only_beyond else np.ones(len(ix),bool))]
        for slot,j in zip((24,23),new):
            if score[j]>score[slot] and rec['x'][j,4]>rec['x'][slot,4]:v[slot]=j
        return v
    return {'incumbent':inc,'full':ix[:25], 'leader_protected':np.r_[0,ix[ix!=0][:24]],
            'two_admissions':admit(False),'wide_only':admit(True)},ix,score


def evaluation(data,fitted,work):
    original=read(work/'answers.json');metrics={};all_heads={}
    for kind,settings in fitted.items():
        rankings={p:{} for p in ARMS}
        for q,rec in data.items():
            pos,_,_=orders(rec,np.asarray(settings['coef']))
            for arm,ix in pos.items():rankings[arm][q]=rec['sm'][ix].tolist()
        for arm,head in rankings.items():
            name=kind+'/'+arm
            rr=[];water=[];hit=0;first=0
            for q,ss in head.items():
                g=original[q];gold={identity(sm) for sm in g['smiles']}
                r=next((j for j,s in enumerate(ss,1) if identity(s) in gold),0)
                rr.append(1/r if r else 0);water.append(data[q]['water']);hit+=int(r>0);first+=int(r==1)
            metrics[name]=dict(n=len(rr),mrr=float(np.mean(rr)),top25=hit,top1=first)
            if any(water):metrics[name]['water_mrr']=float(np.mean(np.asarray(rr)[water]))
            all_heads[name]=head
    # Independently check the two score types that can materially replace first places and final candidates.
    for name in ('physics/full','physical_and_sources/full','physical_and_sources/wide_only'):
        if abs(official(sorted(data),original,all_heads[name])-metrics[name]['mrr'])>1e-12:raise RuntimeError('Organizer disagreement')
    return metrics


def train():
    for name in ('canonicalize_smiles_to_ik14','heavy_atom_composition'):
        setattr(official_metric,name,lru_cache(60000)(getattr(official_metric,name)))
    data={k:load_panel(k,SPECS[k][0],True) for k in ('AP','AQ')}
    evaluations={}
    for test,trainpanel in [('AP','AQ'),('AQ','AP')]:
        exclude={g['key'] for g in read(SPECS[test][0]/'answers.json').values()}
        fitted=fit(list(data[trainpanel].values()),exclude)
        evaluations[test]=evaluation(data[test],fitted,SPECS[test][0])
    base={t:d['physics/incumbent'] for t,d in evaluations.items()}
    eligible=[]
    for k in evaluations['AP']:
        if k.endswith('/incumbent'):continue
        ds=[evaluations[t][k]['mrr']-base[t]['mrr'] for t in data]
        if min(ds)>=-1e-12 and max(ds)>1e-12 and all(evaluations[t][k]['top1']>=base[t]['top1'] and evaluations[t][k]['top25']>=base[t]['top25'] for t in data):
            eligible.append((sum(ds),min(ds),k))
    chosen=max(eligible)[2] if eligible else 'physical_and_sources/incumbent'
    alternative=max((sum(evaluations[t][k]['mrr']-base[t]['mrr'] for t in data),k) for k in evaluations['AP'] if not k.endswith('/incumbent'))[1]
    fitted=fit([r for d in data.values() for r in d.values()])
    payload=dict(chosen=chosen,exploratory_comparator=alternative,columns=COLUMNS,coefficients=fitted,
                 development_metrics=evaluations,development_manifests={t:sha(HERE/t/'manifest.json') for t in data},
                 fit_code_sha256=sha(__file__),protocol_sha256=sha(HERE/'protocol.json'), ranking_protocol_sha256=sha(HERE/'ranking_protocol.json'))
    save(HERE/'policy.json',payload);print('Working',chosen,'alternative',alternative,'replay', {t:(base[t],evaluations[t][chosen],evaluations[t][alternative]) for t in data},flush=True)


def predict(tag,work):
    policy=read(HERE/'policy.json');data=load_panel(tag,work);out=HERE/tag/'orders';out.mkdir(exist_ok=True)
    outputs={};extras={};inc={}
    for q,r in data.items():
        scores={}
        for kind,w in policy['coefficients'].items():
            vs,ix,s=orders(r,np.array(w['coef']))
            scores[kind]=(ix,s)
            for a,v in vs.items():
                k=kind+'_'+a;outputs.setdefault(k,{})[q]=r['sm'][v].tolist()
        inc[q]=r['sm'][:25].tolist()
        ix,s=scores['physical_and_sources'];outidx=ix[~r['aug'][ix]][:50]
        extras[q]={'sm':r['sm'][outidx].tolist(),'score':s[outidx].tolist(),'union_rank':(np.flatnonzero(np.isin(ix,outidx))+1).tolist()}
    for k,h in outputs.items():write_orders(out/(k+'.csv'),h)
    for k,policy_key in [('selected','chosen'),('comparator','exploratory_comparator')]:
        h=outputs[policy[policy_key].replace('/','_')];write_orders(out/(k+'.csv'),h)
    import gzip,json
    with gzip.GzipFile(filename=str(out/'wide_proposals.json.gz'),mode='wb',mtime=0) as f:f.write(json.dumps(extras,separators=(',',':')).encode())
    save(out/'commitment.json',dict(panel=tag,chosen=policy['chosen'],alternative=policy['exploratory_comparator'],
        policy_sha256=sha(HERE/'policy.json'),feature_sha256=sha(HERE/tag/'manifest.json'),files={p.name:sha(p) for p in sorted(out.glob('*.csv'))},
        proposals_sha256=sha(out/'wide_proposals.json.gz')))
    print('Sealed',tag,len(data),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('job');p.add_argument('--input',type=Path);a=p.parse_args()
    if a.job=='fit':train()
    else:predict(a.job,a.input or SPECS[a.job][0])
