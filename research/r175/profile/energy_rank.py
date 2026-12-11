"""Structure-conditioned coarse fragmentation response under the observed acquisition program."""
from collections import Counter,defaultdict
from functools import lru_cache
from pathlib import Path
import argparse,csv,gzip,hashlib,json,sys
import numpy as np
from scipy import linalg
from profile_features import NAMES,aggregate

ROOT=Path(__file__).resolve().parent
ORIG=Path('/workspace/scratch/55dc287f2409')
R174=Path('/tmp/spectre174.KUqdCugJ/package')
PANELS={'AP':'spectre166/panel','AQ':'spectre166/external/full_panel'}

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def put(p,a):p.write_text(json.dumps(a,indent=2,sort_keys=True,allow_nan=False)+'\n')
def gzput(p,a):
    with gzip.GzipFile(str(p),'wb',mtime=0) as f:f.write(json.dumps(a,separators=(',',':'),allow_nan=False).encode())
def load_gz(p):return json.load(gzip.open(p))
def salt(k):return int.from_bytes(hashlib.sha256(('R175 energy profile|'+k).encode()).digest()[:8],'big')


@lru_cache(180000)
def features(sm):
    from rdkit import Chem
    from rdkit.Chem import rdMolDescriptors as rd,rdFingerprintGenerator as gen
    mol=Chem.MolFromSmiles(sm)
    if mol is None:return None
    if not hasattr(features,'fingerprinter'):features.fingerprinter=gen.GetMorganGenerator(radius=2,fpSize=512)
    return features.fingerprinter.GetFingerprintAsNumPy(mol), np.array([
        rd.CalcExactMolWt(mol),mol.GetNumHeavyAtoms(),rd.CalcNumRotatableBonds(mol),
        rd.CalcNumRings(mol),rd.CalcNumAromaticRings(mol),rd.CalcNumHBD(mol),
        rd.CalcNumHBA(mol),rd.CalcTPSA(mol),rd.CalcFractionCSP3(mol),Chem.GetFormalCharge(mol)],dtype='f4')


def raw_matrix(names):
    fs=[features(sm) for sm in names];good=np.array([x is not None for x in fs])
    x=np.zeros((len(names),522),dtype='f4')
    for i,v in enumerate(fs):
        if v is not None:x[i,:512]=v[0];x[i,512:]=v[1]
    return good,x


def fit():
    from rdkit import Chem
    from rdkit.Chem.Scaffolds import MurckoScaffold
    src=load_gz(ROOT/'training_profile.json.gz');sm=src['smiles'];keys=sorted(sm);mapping={k:i for i,k in enumerate(keys)}
    raw=[sm[k] for k in keys];valid,x=raw_matrix(raw);assert valid.all()
    scaffold=[MurckoScaffold.MurckoScaffoldSmiles(mol=Chem.MolFromSmiles(s)) for s in raw]
    group=np.array([g or k for g,k in zip(scaffold,keys,strict=True)])
    train=np.array([salt(g)%5!=0 for g in group]);assert not(set(group[train])&set(group[~train]))
    med=x[train,512:].mean(0);sd=x[train,512:].std(0).clip(.01)
    x[:,512:]=np.clip((x[:,512:]-med)/sd,-7,7)
    mats=defaultdict(list)
    for k,s,y in src['training']:mats[s].append((mapping[k],y))
    parameters=dict(desc_mean=med,desc_sd=sd);summaries={};conditions=[]
    for name,items in sorted(mats.items()):
        ids=np.array([i for i,_ in items]);y=np.array([a for _,a in items]);tr=train[ids]
        if tr.sum()<60 or sum(~tr)<15:continue
        ix=len(conditions);conditions.append(name);xt=x[ids[tr]].astype(float);yt=y[tr]
        xm=xt.mean(0);ym=yt.mean(0);xt-=xm
        reg=16.+.006*len(xt)
        beta=linalg.solve(xt.T@xt+reg*np.eye(xt.shape[1]),xt.T@(yt-ym),assume_a='pos')
        off=ym-xm@beta
        val=x[ids[~tr]]@beta+off;step=y[~tr]-val
        cov=np.cov(step,rowvar=False);cov=.75*cov+.25*np.diag(np.diag(cov))+np.eye(6)*.0001
        inv=linalg.inv(cov)
        parameters.update({f'b{ix}':beta.astype('f4'),f'o{ix}':off.astype('f4'),f'p{ix}':inv.astype('f4'),f'v{ix}':cov[0,0]})
        err0=((y[~tr]-ym)**2).mean(0);err1=(step**2).mean(0)
        masses=x[ids[~tr],512];order=np.argsort(masses);perm=order.copy()
        # Pair each measured structure with the nearest different-scaffold calibration candidate by mass.
        for j,i in enumerate(order):
            left=j-1;right=j+1
            while left>=0 and group[ids[~tr][order[left]]]==group[ids[~tr][i]]:left-=1
            while right<len(order) and group[ids[~tr][order[right]]]==group[ids[~tr][i]]:right+=1
            alternatives=[order[z] for z in (left,right) if 0<=z<len(order)]
            perm[i]=min(alternatives,key=lambda v:abs(masses[i]-masses[v])) if alternatives else i
        dist=lambda d:np.einsum('ij,jk,ik->i',d,inv,d)
        compare=dist(y[~tr]-val[perm])-dist(step)
        summaries[name]=dict(fitting=int(tr.sum()),calibration=int(sum(~tr)),r2=(1-err1/np.maximum(err0,1e-15)).tolist(),
            wins=int(sum(compare>1e-8)),ties=int(sum(abs(compare)<=1e-8)),pair_accuracy=float((np.sum(compare>1e-8)+.5*np.sum(abs(compare)<=1e-8))/len(compare)))
    parameters['conditions']=np.array(conditions);np.savez_compressed(ROOT/'profile_model.npz',**parameters)
    put(ROOT/'profile_training.json',dict(n=len(keys),fitting=int(train.sum()),calibration=int(sum(~train)),conditions=summaries,
        raw_condition_scans=src['raw_counts'],fit_scaffold_groups=len(set(group[train])),cal_scaffold_groups=len(set(group[~train])),
        training_sha256=sha(ROOT/'training_profile.json.gz'),model_sha256=sha(ROOT/'profile_model.npz'),protocol_sha256=sha(ROOT/'protocol.md')))
    print('fitted',len(keys),len(conditions),flush=True)


def predicted_profiles(candidate_smiles,observation,model):
    good,x=raw_matrix(candidate_smiles)
    x[:,512:]=np.clip((x[:,512:]-model['desc_mean'])/model['desc_sd'],-7,7)
    out={}
    for name in observation:
        if name not in model['conditions']:continue
        j=list(model['conditions']).index(name)
        out[name]=(x@model[f'b{j}']+model[f'o{j}'],model[f'p{j}'],model[f'v{j}'])
    return good,out


def cost(params,profile,n):
    shape=np.zeros(n);survival=np.zeros(n);used=0
    for key,y in profile.items():
        if key not in params:continue
        pred,inv,var=params[key];d=pred-y;used+=1
        shape-=.5*np.minimum(25,np.einsum('ij,jk,ik->i',d,inv,d,optimize=True))
        survival-=.5*np.minimum(25,d[:,0]**2/var)
    return shape/max(used,1),survival/max(used,1),used


def predict():
    from common162 import cases,read_orders,write_orders
    archived=load_gz(R174/'inputs/ranking/integration_inputs.json.gz')
    model=dict(np.load(ROOT/'profile_model.npz'))
    allrows={}
    for tag,folder in PANELS.items():allrows.update(cases(ORIG/folder/'masked.parquet'))
    profile={q:aggregate(rows) for q,rows in allrows.items()}
    eligible={q:set(v)&set(model['conditions']) for q,v in profile.items()}
    obs={q:sorted(v.items()) for q,v in profile.items()}
    ids={};snap={};lists={k:{} for k in ('parent','primary','profile_only','survival','control')}
    nh=ROOT/'score_inputs';nh.mkdir(exist_ok=True)
    for tag in PANELS:
        parents=read_orders(ORIG/'spectre171/results'/tag/'parent.csv')
        for q in sorted(q for q in archived if q.startswith(tag)):
            case=archived[q];ss=[case['smiles'][i] for i in case['parent']] if case['active'] else case['parent']
            assert ss[:25]==parents[q]
            baseline=np.load(R174/'inputs/ranking'/(q+'.npz'))['score'];n=len(ss);assert len(baseline)==n
            common=eligible[q]
            others=[c for c in profile if c!=q and c[:2]==tag and common and common==eligible[c]]
            decoy=(min(others,key=lambda c:abs(np.median([r['precursor_mz'] for r in allrows[c]])-np.median([r['precursor_mz'] for r in allrows[q]]))) if others else None)
            if common:
                good,pr=predicted_profiles(ss,profile[q],model)
                shape,one,count=cost(pr,profile[q],n)
                ctrl=cost(pr,profile[decoy],n)[0] if decoy else np.zeros(n)
            else:
                good=np.ones(n,bool);shape=np.zeros(n);one=np.zeros(n);ctrl=np.zeros(n);count=0
            ids[q]=dict(n=n,eligible=int(good.sum()),conditions=sorted(common),control=decoy)
            path=nh/(q+'.npz');np.savez_compressed(path,baseline=baseline,good=good,profile=shape,survival=one,control=ctrl)
            arrays=dict(parent=baseline,primary=baseline+.5*shape,
                profile_only=shape if count else baseline,survival=baseline+.5*one,control=baseline+.5*ctrl)
            for name,score in arrays.items():
                idx=np.arange(n);ii=np.flatnonzero(good)
                idx[ii]=ii[np.argsort(-score[ii],kind='stable')]
                lists[name][q]=[ss[i] for i in idx[:25]]
            snap[q]=sha(path)
    for arm,x in lists.items():write_orders(ROOT/(arm+'.csv'),x)
    put(ROOT/'masked_queries.json',ids)
    put(ROOT/'profile_lock.json',dict(code=sha(__file__),features=sha(ROOT/'profile_features.py'),
        model=sha(ROOT/'profile_model.npz'),inputs=snap,top25={a:sha(ROOT/(a+'.csv')) for a in lists}))


def grade(external):
    docs=json.loads((ROOT/'profile_lock.json').read_text());target=ROOT/'profile_targets.json'
    arms=('parent','primary','profile_only','survival','control')
    if external:
        import csv
        from common162 import read,read_orders
        from grade162 import official
        fixtures=read(R174/'inputs/ranking/outcomes.json');gold={}
        for tag,folder in PANELS.items():gold[tag]=read(ORIG/folder/'answers.json')
        trained=load_gz(ROOT/'training_profile.json.gz')['smiles']
        overlaps={tag:[q for q,r in g.items() if r['key'] in trained] for tag,g in gold.items()}
        assert not any(overlaps.values()),overlaps
        organizer={tag:{arm:official(sorted(g),g,read_orders(ROOT/(arm+'.csv'))) for arm in arms} for tag,g in gold.items()}
        put(target,dict(correct={q:g['correct_indices'] for q,g in fixtures.items()},organizer=organizer,training_test_overlap=overlaps))
    fixtures=json.loads(target.read_text());meta=json.loads((ROOT/'masked_queries.json').read_text())
    ranks={}
    for q,target_ix in fixtures['correct'].items():
        p=ROOT/'score_inputs'/(q+'.npz');assert sha(p)==docs['inputs'][q]
        with np.load(p) as z:
            b=z['baseline'];h=z['profile'];ss=z['survival'];ctrl=z['control'];ii=np.flatnonzero(z['good'])
            arrays=(b,b+.5*h,h if meta[q]['conditions'] else b,b+.5*ss,b+.5*ctrl)
        ranks[q]={}
        for arm,a in zip(arms,arrays,strict=True):
            idx=np.arange(len(b));idx[ii]=ii[np.argsort(-a[ii],kind='stable')]
            hit=np.flatnonzero(np.isin(idx,target_ix));ranks[q][arm]=int(hit[0]+1) if len(hit) else 0
    stats={}
    for tag in PANELS:
        ids=[q for q in ranks if q.startswith(tag)];stats[tag]={}
        for arm in arms:
            r=np.array([ranks[q][arm] for q in ids]);rr=np.where((r>0)&(r<=25),1/r.clip(1),0)
            s=dict(mrr=float(rr.mean()),first=int(sum(r==1)),top3=int(sum((r>0)&(r<=3))),top25=int(sum(rr>0)),n=len(ids),
                   queries_supported=sum(bool(meta[q]['conditions']) for q in ids))
            assert abs(s['mrr']-fixtures['organizer'][tag][arm])<1e-12
            stats[tag][arm]=s
    delta={k:v['primary']['mrr']-v['parent']['mrr'] for k,v in stats.items()}
    checks=dict(mean_delta=np.mean(list(delta.values()))>=.05,AQ_delta=delta['AQ']>=.025,AP_nonnegative=delta['AP']>=0,
        early_gain=any(sum(v['primary'][z]-v['parent'][z] for v in stats.values())>0 for z in ('first','top3')))
    put(ROOT/'profile_grade.json',dict(panels=stats,ranks=ranks,delta=delta,checks={k:bool(v) for k,v in checks.items()},
        passes=all(checks.values()),explicit_held_out=True,control_pairs={tag:sum(v['control'] is not None for q,v in meta.items() if q.startswith(tag)) for tag in PANELS}))
    print('verified',delta,checks,flush=True)


if __name__=='__main__':
    from rdkit import RDLogger
    RDLogger.DisableLog('rdApp.*')
    p=argparse.ArgumentParser();p.add_argument('action',choices=['project','replay','fit']);args=p.parse_args()
    if args.action=='fit':fit()
    elif args.action=='project':fit();predict();grade(True)
    else:grade(False)
