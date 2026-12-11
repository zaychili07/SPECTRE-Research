"""Select on out-of-fold development; apply the one frozen policy to arbitrary masked panels."""
from __future__ import annotations
import argparse
from dataclasses import dataclass
from pathlib import Path
import hashlib

import numpy as np
from common162 import identity,read,read_orders,sha,save,write_orders
from vertex import ROOT,STUDY,BASE,MODELS,load_queries,fit,order,full_scores,unit,MASKS
from grade162 import correct

BRANCHES=['parent',*MODELS,'measured','dehydrated','committee','measured+physics','measured+two','physical_head']
def key(v):
    k=identity(str(v))
    if k is None: raise ValueError('Invalid candidate '+str(v))
    return k

def inputs(tag):
    return {arm:read_orders(path) for arm,path in [
        ('measured',STUDY/'wide'/tag/'admission.csv'),
        ('dehydrated',STUDY/'dehydrated/orders/augmented'/tag/'admit_full.csv')]}

def candidates(q,weights,ext):
    # All arms produce actual structures and can be checked with the organizer grader.
    out={'parent':q.sm[:25].tolist()}
    for name in MODELS:
        out[name]=q.sm[order(q,weights,name)].tolist()
    for name,ss in ext.items():
        out[name]=ss[q.name]
    # The committee combines normalized expert probability distributions. Each expert owns a
    # fixed total mass and can propose a new leader. Ties retain the old order.
    values={key(s):[str(s),0.] for s in q.sm[:25]}
    power=np.arange(1,26,dtype=float)**-1.35
    for name,mass in [('measured',.4),('dehydrated',.25),('learned/.88/1/open',.2),('parent',.15)]:
        for s,prob in zip(out[name],mass*power/power.sum()):
            values.setdefault(key(s),[str(s),0.])[1]+=prob
    out['committee']=[v[0] for v in sorted(values.values(),key=lambda v:-v[1])[:25]]
    index={key(s):i for i,s in enumerate(q.sm)}
    for name,anchor,scale,dual in [('measured+physics','measured',.55,False),
                                   ('measured+two','measured',.55,True),('physical_head','parent',.55,False)]:
        seq=out[anchor];ii=[index.get(key(s)) for s in seq]
        graph=np.array([q.signals[i,0] if i is not None else 0. for i in ii])
        score=-np.log(np.arange(1,26))+scale*graph
        if dual:
            bound=np.array([q.signals[i,3] if i is not None else 0. for i in ii])
            score+=.35*unit(bound)
        out[name]=[seq[i] for i in np.argsort(-score,kind='stable')]
    return out

def summary(rows):
    ranks=np.asarray(rows)
    return {'n':len(rows),'mrr':float(np.mean(1./np.where(ranks>0,ranks,np.inf))),
            'top1':int((ranks==1).sum()),'hits':int((ranks>0).sum())}

def assess(records,arm):
    return {g:summary([r[arm] for r in records if ok(r)]) for g,ok in [
        ('AP',lambda r:r['panel']=='AP'),('AQ',lambda r:r['panel']=='AQ'),
        ('nonwater',lambda r:not r['water']),('water',lambda r:r['water'])]}

def quality(metrics,parent):
    gains=[metrics[x]['mrr']-parent[x]['mrr'] for x in ('AP','AQ')]
    return ((sum(gains)/2)+min(0,min(gains))/2, sum(metrics[x]['hits'] for x in ('AP','AQ')),
            sum(metrics[x]['top1'] for x in ('AP','AQ')))

def train():
    views={tag:load_queries(tag,with_truth=True) for tag in ('AP','AQ')}
    supplied={tag:inputs(tag) for tag in views}
    gold={tag:read(MASKS[tag].parent/'answers.json') for tag in views}
    allq=[q for table in views.values() for q in table.values()]
    fold=lambda q:int.from_bytes(hashlib.sha256(('R168 ranker|'+q.truth).encode()).digest()[:4],'big')%5
    records=[];oof={a:{} for a in BRANCHES};folds=[]
    for k in range(5):
        held=[q for q in allq if fold(q)==k]
        w=fit([q for q in allq if fold(q)!=k],{q.truth for q in held})
        folds.append(dict(group=k,n=len(held),weights=w.tolist()))
        for q in held:
            tag=q.name[:2];orders=candidates(q,w,supplied[tag]);r=dict(panel=tag,water=q.water,case=q.name)
            true={key(s) for s in gold[tag][q.name]['smiles']}
            for arm,order_ in orders.items():
                klist=[key(s) for s in order_]
                if len(klist)!=25 or len(set(klist))!=25:raise ValueError('Invalid final candidates')
                r[arm]=next((j for j,v in enumerate(klist,1) if v in true),0)
                oof[arm][q.name]=order_
            records.append(r)
    metrics={a:assess(records,a) for a in BRANCHES}
    # Data from the unchanged panels is development. Choose subgroup policies only on
    # training-split predictions, weighting both development laboratories/panels equally.
    options=[]
    for wet in BRANCHES:
        for dry in BRANCHES:
            temp=[dict(r,pick=r[wet if r['water'] else dry]) for r in records]
            d=assess(temp,'pick')
            objective=quality(d,metrics['parent'])
            options.append((objective,-int(wet!=dry),-BRANCHES.index(wet)-BRANCHES.index(dry),wet,dry,d))
    selected=max(options,key=lambda z:z[:3])
    # If all improvements vanish, retain the best genuine alternative as a named challenger
    # for comparison, never substitute an arbitrary search over the external labels.
    if selected[3:5]==('parent','parent'):
        selected=max((v for v in options if v[3:5]!=('parent','parent')),key=lambda z:z[:3])
    _,_,_,wet,dry,dev=selected
    weights=fit(allq)
    policy={'water':wet,'other':dry,'weights':weights.tolist(),'dev_oof':dev,
            'metric':'MRR@25','reference_model_sha256':sha(STUDY/'calibration/model.npz'),
            'adduct_model_sha256':sha(STUDY/'dehydrated/weights.npz'),
            'code':{p.name:sha(p) for p in (ROOT/'vertex.py',ROOT/'run.py',ROOT/'protocol.json')}}
    save(ROOT/'policy.json',policy)
    save(ROOT/'development.json',dict(baseline=metrics['parent'],selected=dev,water=wet,other=dry,
         oof=metrics,folds=folds,selection_scope='Development method selection; no AS/AT/AR outcomes',
         comparisons={r['case']:{'wet':r['water'],'old_rank':r['parent'],'oof_rank':r[wet if r['water'] else dry]} for r in records}))
    for tag in views:
        out=ROOT/'development_outputs'/tag;out.mkdir(parents=True,exist_ok=True)
        write_orders(out/'oof.csv',{c:oof[wet if q.water else dry][c] for c,q in views[tag].items()})
    print('selected',wet,dry,'baseline',metrics['parent'],'development',dev,flush=True)


def predict(tag,mask=None):
    policy=read(ROOT/'policy.json')
    for name,h in policy['code'].items():
        if sha(ROOT/name)!=h:raise ValueError('Policy implementation mismatch: '+name)
    queries=load_queries(tag,mask);extra=inputs(tag);out={};w=np.array(policy['weights'])
    for c,q in queries.items():
        arm=policy['water'] if q.water else policy['other']
        out[c]=candidates(q,w,extra)[arm]
    dest=ROOT/'predictions'/tag;dest.mkdir(parents=True,exist_ok=True)
    write_orders(dest/'r168.csv',out)
    save(dest/'receipt.json',dict(policy=sha(ROOT/'policy.json'),masked=sha(mask or MASKS[tag]),n=len(out),output=sha(dest/'r168.csv')))
    print(tag,len(out),sha(dest/'r168.csv'),flush=True)


if __name__=='__main__':
    from rdkit import RDLogger
    RDLogger.DisableLog('rdApp.*')
    ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['train','predict'])
    ap.add_argument('--panel');ap.add_argument('--mask',type=Path);args=ap.parse_args()
    if args.mode=='train':train()
    else:predict(args.panel,args.mask)
