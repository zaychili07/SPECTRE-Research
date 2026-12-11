"""Fit separate absolute and signed within-molecule energy-response models."""
from collections import defaultdict
from itertools import combinations
from pathlib import Path
import argparse,gzip,json,sys
import numpy as np
from scipy import linalg
THIS=Path(__file__).resolve().parent
sys.path.insert(0,str(THIS.parent/'profile'))
import energy_rank as first
from profile_features import shape,aggregate
from energy_rank import R174,ORIG,PANELS,features,raw_matrix,salt,put,sha,load_gz,gzput

def pair_name(a,b):
    return a+'~'+b

def extend(profile):
    out=dict(profile)
    for a,b in combinations(sorted(profile),2):
        if a.split('@')[0]==b.split('@')[0]:out[pair_name(a,b)]=np.asarray(profile[b])-profile[a]
    return out


def acquire():
    wet=load_gz(R174/'inputs/train.json.gz');sm0=load_gz(R174/'inputs/train_structures.json.gz');by=defaultdict(list);sm={}
    for r in wet:
        k=r['key'];sig='[M-H2O+H]+@'+r['program'];m,w=r['raw_wet'][0]
        y=shape(dict(precursor_mz=r['wet_prec'],ms2_mzs=m,ms2_normalized_intensities=w))
        if y is None:continue
        by[k,sig].append(y);sm[k]=sm0[r['source_key']]
    gzput(THIS/'wet_training.json.gz',dict(rows=[(k,s,np.median(v,axis=0).tolist()) for (k,s),v in sorted(by.items())],smiles=sm))
    # Validate that >=1%-of-base product profiles are transferable between full and filtered releases on existing matched inputs.
    b=ORIG/'spectre166/external/full_peak_audit'
    def get(p):
        with gzip.open(p,'rt') as h:return {v['title']:v for line in h if (v:=json.loads(line))}
    a=get(b/'matched_original.jsonl.gz');f=get(b/'matched_filtered.jsonl.gz')
    assert a.keys()==f.keys()
    errors=[]
    def obs(x):return shape(dict(precursor_mz=float(x['pepmass']),ms2_mzs=x['mzs'],ms2_normalized_intensities=x['intensities']))
    for key in a:
        u,v=obs(a[key]),obs(f[key])
        assert (u is None)==(v is None)
        if u is not None:errors.append(np.array(u)-v)
    put(THIS/'view_equivalence.json',dict(scans=len(a),evaluable=len(errors),maximum_absolute_profile_difference=float(np.max(abs(np.array(errors)))),matched_sets_sha=[sha(b/'matched_original.jsonl.gz'),sha(b/'matched_filtered.jsonl.gz')]))
    assert np.max(abs(np.array(errors)))<1e-9


def fit():
    from rdkit import Chem
    from rdkit.Chem.Scaffolds import MurckoScaffold
    src=load_gz(first.ROOT/'training_profile.json.gz');wet=load_gz(THIS/'wet_training.json.gz')
    allsm={**src['smiles'],**wet['smiles']};by=defaultdict(dict)
    for k,s,y in [*src['training'],*wet['rows']]:by[k][s]=np.array(y)
    keys=sorted(allsm);ix={k:i for i,k in enumerate(keys)}
    valid,x=raw_matrix([allsm[k] for k in keys]);assert valid.all()
    fitmask=np.array([salt(MurckoScaffold.MurckoScaffoldSmiles(mol=Chem.MolFromSmiles(allsm[k])) or k)%5!=0 for k in keys])
    med=x[fitmask,512:].mean(0);sd=x[fitmask,512:].std(0).clip(.01);x[:,512:]=np.clip((x[:,512:]-med)/sd,-7,7)
    targets=defaultdict(list)
    for k,vals in by.items():
        for s,y in extend(vals).items():targets[s].append((ix[k],y))
    par=dict(desc_mean=med,desc_sd=sd);sigs=[];report={}
    for s,vals in sorted(targets.items()):
        ids=np.array([i for i,_ in vals]);y=np.array([e for _,e in vals]);tr=fitmask[ids]
        if sum(tr)<60 or sum(~tr)<15:continue
        j=len(sigs);sigs.append(s);xt=x[ids[tr]].astype(float);yt=y[tr];xm=xt.mean(0);ym=yt.mean(0);xt-=xm
        beta=linalg.solve(xt.T@xt+(16+.006*len(xt))*np.eye(xt.shape[1]),xt.T@(yt-ym),assume_a='pos')
        off=ym-xm@beta;err=x[ids[~tr]]@beta+off-y[~tr]
        cov=np.cov(err,rowvar=False);cov=.75*cov+.25*np.diag(np.diag(cov))+np.eye(6)*.0001
        par.update({f'b{j}':beta.astype('f4'),f'o{j}':off.astype('f4'),f'p{j}':linalg.inv(cov).astype('f4')})
        report[s]=dict(train=int(sum(tr)),calibration=int(sum(~tr)),r2=(1-(err**2).mean(0)/np.maximum(((y[~tr]-ym)**2).mean(0),1e-15)).tolist())
    par['conditions']=np.array(sigs);np.savez_compressed(THIS/'dynamic_model.npz',**par)
    put(THIS/'model_facts.json',dict(conditions=report,reference_molecules=len(keys),wet_reference_molecules=len(wet['smiles']),
        training_sha=[sha(first.ROOT/'training_profile.json.gz'),sha(THIS/'wet_training.json.gz')],protocol=sha(THIS/'protocol.md')))
    print('conditions',len(sigs),'molecules',len(keys),flush=True)


def score(x,model,profile):
    static=[];dynamic=[]
    for s,y in extend(profile).items():
        if s not in model['conditions']:continue
        j=list(model['conditions']).index(s);d=x@model[f'b{j}']+model[f'o{j}']-y
        loss=-.5*np.minimum(25,np.einsum('ij,jk,ik->i',d,model[f'p{j}'],d,optimize=True))
        (dynamic if '~' in s else static).append(loss)
    a=np.mean(static,axis=0) if static else np.zeros(len(x));b=np.mean(dynamic,axis=0) if dynamic else a
    return a,b,bool(dynamic)


def predict():
    from common162 import cases,read_orders,write_orders
    source=load_gz(R174/'inputs/ranking/integration_inputs.json.gz');model=dict(np.load(THIS/'dynamic_model.npz'))
    rows={}
    for tag,f in PANELS.items():rows.update(cases(ORIG/f/'masked.parquet'))
    obs={q:aggregate(v) for q,v in rows.items()}
    cond={q:set(p)&set(model['conditions']) for q,p in obs.items()}
    out=THIS/'score_inputs';out.mkdir(exist_ok=True)
    metadata={};heads={a:{} for a in ('parent','primary','absolute','slope','control')};snaps={}
    for q,rec in sorted(source.items()):
        sm=[rec['smiles'][i] for i in rec['parent']] if rec['active'] else rec['parent']
        z=np.load(R174/'inputs/ranking'/(q+'.npz'));baseline=z['score']
        good,x=raw_matrix(sm);x[:,512:]=np.clip((x[:,512:]-model['desc_mean'])/model['desc_sd'],-7,7)
        a,b,has_dyn=score(x,model,obs[q]);combined=(a+b)/2 if has_dyn else a
        others=[v for v in rows if v[:2]==q[:2] and v!=q and cond[v]==cond[q] and cond[q]]
        donor=min(others,key=lambda v:abs(np.median([r['precursor_mz'] for r in rows[v]])-np.median([r['precursor_mz'] for r in rows[q]]))) if others else None
        ctrl=np.zeros(len(sm))
        if donor:
            da,db,dy=score(x,model,obs[donor]);ctrl=(da+db)/2 if dy else da
        vals=dict(parent=baseline,primary=baseline+.5*combined,absolute=baseline+.5*a,
            slope=baseline+.5*(b if has_dyn else 0.),control=baseline+.5*ctrl)
        for label,values in vals.items():
            idx=np.arange(len(sm));ii=np.flatnonzero(good);idx[ii]=ii[np.argsort(-values[ii],kind='stable')]
            heads[label][q]=[sm[i] for i in idx[:25]]
        path=out/(q+'.npz');np.savez_compressed(path,good=good,**vals)
        snaps[q]=sha(path);metadata[q]=dict(conditions=sorted(cond[q]),dynamic=has_dyn,control=donor)
    for a,orders in heads.items():write_orders(THIS/(a+'.csv'),orders)
    put(THIS/'masks.json',metadata);put(THIS/'lock.json',dict(code=sha(__file__),model=sha(THIS/'dynamic_model.npz'),
        protocol=sha(THIS/'protocol.md'),inputs=snaps,heads={a:sha(THIS/(a+'.csv')) for a in heads}))


def grade(original):
    lock=json.loads((THIS/'lock.json').read_text());masks=json.loads((THIS/'masks.json').read_text());arms=('parent','primary','absolute','slope','control')
    if original:
        from common162 import read,read_orders
        from grade162 import official
        matches=read(R174/'inputs/ranking/outcomes.json');truth={tag:read(ORIG/folder/'answers.json') for tag,folder in PANELS.items()}
        known=set(load_gz(first.ROOT/'training_profile.json.gz')['smiles'])|set(load_gz(THIS/'wet_training.json.gz')['smiles'])
        overlaps={t:[q for q,g in vals.items() if g['key'] in known] for t,vals in truth.items()}
        assert not any(overlaps.values()),overlaps
        organizer={t:{a:official(sorted(vals),vals,read_orders(THIS/(a+'.csv'))) for a in arms} for t,vals in truth.items()}
        put(THIS/'targets.json',dict(indices={q:v['correct_indices'] for q,v in matches.items()},organizer=organizer,reference_overlap=overlaps))
    truth=json.loads((THIS/'targets.json').read_text());ranks={}
    for q,ix in truth['indices'].items():
        path=THIS/'score_inputs'/(q+'.npz');assert sha(path)==lock['inputs'][q]
        with np.load(path) as f:
            ii=np.flatnonzero(f['good']);idx=np.arange(len(f['good']));ranks[q]={}
            for a in arms:
                idx[ii]=ii[np.argsort(-f[a][ii],kind='stable')];pos=np.flatnonzero(np.isin(idx,ix))
                ranks[q][a]=int(pos[0]+1) if len(pos) else 0
    out={}
    for t in PANELS:
        ids=[q for q in ranks if q.startswith(t)];out[t]={}
        for a in arms:
            r=np.array([ranks[q][a] for q in ids]);m=np.where((r>0)&(r<=25),1/np.maximum(r,1),0).mean()
            assert abs(m-truth['organizer'][t][a])<1e-12
            out[t][a]=dict(mrr=m,first=int(sum(r==1)),top3=int(sum((r>0)&(r<=3))),top25=int(sum((r>0)&(r<=25))))
    delta={t:p['primary']['mrr']-p['parent']['mrr'] for t,p in out.items()}
    gates=dict(mean_delta=bool(np.mean(list(delta.values()))>=.05),aq_gain=bool(delta['AQ']>=.025),
        ap_nonnegative=bool(delta['AP']>=0),pooled_early=any(sum(p['primary'][k]-p['parent'][k] for p in out.values())>0 for k in ('first','top3')))
    put(THIS/'decision.json',dict(panels=out,ranks=ranks,delta=delta,gates=gates,passes=all(gates.values()),
        support={t:sum(bool(v['conditions']) for q,v in masks.items() if q.startswith(t)) for t in PANELS},
        dynamic={t:sum(v['dynamic'] for q,v in masks.items() if q.startswith(t)) for t in PANELS}))
    print(delta,gates,flush=True)

if __name__=='__main__':
    from rdkit import RDLogger
    RDLogger.DisableLog('rdApp.*')
    p=argparse.ArgumentParser();p.add_argument('mode',choices=('project','fit','replay'));a=p.parse_args()
    if a.mode=='project':acquire();fit();predict();grade(True)
    elif a.mode=='fit':fit()
    else:grade(False)
