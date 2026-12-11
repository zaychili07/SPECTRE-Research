"""Fit top-rival logistic margins weighted by exact truncated reciprocal-rank swaps."""
import argparse,csv,hashlib
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from common162 import read,save,sha,write_orders
from vertex import load_queries,log_prior,target_index
from grade162 import correct,official
from rdkit import RDLogger

HERE=Path(__file__).resolve().parent
BASE=HERE.parents[2]
ARMS=('parent','swap','guard')
def mat(q):
    p=log_prior(q,.88)
    return np.column_stack([q.fitted,np.clip((p-np.median(p))/3,-4,4)]),p

def rr(rank):
    return np.where(rank<=25,1./rank,0.)

def fit(queries,purged=()):
    data=[]
    for q in queries:
        pos=target_index(q)
        if pos is None or q.truth in purged:continue
        x,p=mat(q);keep=~np.isin(q.key,list(purged))
        data.append((x[keep],p[keep],np.count_nonzero(keep[:pos])))
    if not data:raise ValueError('No training examples')
    w=np.zeros(data[0][0].shape[1])
    for _ in range(3):
        all_x=[];all_p=[];weights=[]
        for x,p,pos in data:
            order=np.argsort(-(p+x@w),kind='stable')
            ranks=np.empty(len(order),int);ranks[order]=np.arange(1,len(order)+1)
            neg=order[order!=pos][:25]
            impact=abs(rr(ranks[pos])-rr(ranks[neg]))
            all_x.append(x[pos]-x[neg]);all_p.append(p[pos]-p[neg])
            weights.append(impact/(impact.sum()*len(data)))
        xx=np.concatenate(all_x);pp=np.concatenate(all_p);ww=np.concatenate(weights)
        def objective(v):
            gap=pp+xx@v
            return np.sum(ww*np.logaddexp(0,-gap))+.06*(v@v),(-ww*expit(-gap))@xx+.12*v
        result=minimize(objective,w,method='L-BFGS-B',jac=True,options={'gtol':1e-8})
        if not result.success:raise ArithmeticError(result.message)
        w=.5*(w+result.x)
    return w

def predict(q,w):
    x,prior=mat(q);score=prior+x@w;order=np.argsort(-score,kind='stable')
    guarded=np.r_[0,order[order!=0]] if score[order[0]]-score[0]<np.log(2) else order
    return {'parent':q.sm[:25].tolist(),'swap':q.sm[order[:25]].tolist(),'guard':q.sm[guarded[:25]].tolist()}

def train():
    data={};gold={}
    from vertex import MASKS
    for tag in ('AP','AQ'):
        data.update(load_queries(tag,with_truth=True));gold.update(read(MASKS[tag].parent/'answers.json'))
    folds={c:int.from_bytes(hashlib.sha256(('R168 ranker|'+q.truth).encode()).digest()[:4],'big')%5 for c,q in data.items()}
    masked={c:q for c,q in data.items()}
    preds={arm:{} for arm in ARMS};weights=[]
    for fold in range(5):
        held={q.truth for c,q in data.items() if folds[c]==fold}
        w=fit([q for c,q in data.items() if folds[c]!=fold],held);weights.append(w.tolist())
        for c,q in masked.items():
            if folds[c]!=fold:continue
            for arm,seq in predict(q,w).items():preds[arm][c]=seq
    final=fit(list(data.values()));save(HERE/'fitted.json',dict(w=final.tolist(),weights_by_fold=weights,folds=folds,
        source=sha(HERE/'rank_swap.py'),protocol=sha(HERE/'protocol.json'),basevertex=sha(BASE/'spectre168/ranker/vertex.py')))
    ranks={a:{c:next((i for i,s in enumerate(order,1) if correct(gold[c],s)),0) for c,order in pred.items()} for a,pred in preds.items()}
    summary={}
    for tag in ('AP','AQ'):
        names=sorted(c for c in data if c.startswith(tag));summary[tag]={}
        for a in ARMS:
            vals=[ranks[a][c] for c in names];before=[ranks['parent'][c] for c in names]
            score=np.mean([1/v if v else 0 for v in vals])
            summary[tag][a]=dict(mrr=float(score),hits=sum(v>0 for v in vals),first=sum(v==1 for v in vals),
                                  gained=sum(v>0 and b==0 for v,b in zip(vals,before)),lost=sum(v==0 and b>0 for v,b in zip(vals,before)))
            assert abs(score-official(names,gold,preds[a]))<1e-12
            dst=HERE/'oof'/tag;dst.mkdir(exist_ok=True,parents=True);write_orders(dst/(a+'.csv'),{c:preds[a][c] for c in names})
    save(HERE/'oof.json',dict(stats=summary,ranks=ranks,group='normalized truth hash',weights=sha(HERE/'fitted.json')))
    print(summary,flush=True)
def infer(tag,mask):
    model=read(HERE/'fitted.json')
    if sha(HERE/'rank_swap.py')!=model['source'] or sha(BASE/'spectre168/ranker/vertex.py')!=model['basevertex']:raise ValueError('Implementation no longer matches the training receipt')
    preds={a:{} for a in ARMS};q=load_queries(tag,mask)
    for c,item in q.items():
        for a,seq in predict(item,np.asarray(model['w'])).items():preds[a][c]=seq
    dst=HERE/'predictions'/tag;dst.mkdir(exist_ok=True,parents=True)
    for a,v in preds.items():write_orders(dst/(a+'.csv'),v)
    save(dst/'lock.json',dict(fitted=sha(HERE/'fitted.json'),mask=sha(mask),outputs={a:sha(dst/(a+'.csv')) for a in ARMS}))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('cmd',choices=['fit','infer']);p.add_argument('--tag');p.add_argument('--mask',type=Path)
    a=p.parse_args();RDLogger.DisableLog('rdApp.*')
    if a.cmd=='fit':train()
    else:infer(a.tag,a.mask)
