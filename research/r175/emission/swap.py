"""Diagnose and predict one targeted exchange of R171 heights in each acquisition."""
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits
from oracle import ROOT,records,write,report
from emission import encode,predict,sha
from study import get_lock,parents,output,metrics,changes
from metrics173 import measured_assignment


def swaps(c,r,means):
    m,h=output(c,r['wet_prec']);idx=np.searchsorted(c['m'],m)
    p=c['full'][idx];eh=p@means
    mass=max(1.,sum(c['full']@means));energy=max(1.,sum(c['full']@(means**2)))
    cnt=max(1.,sum(c['full'][:,3:].sum(1)))
    base=2*eh/energy-p[:,0]/mass
    u=base[:,None]*h+2.*(p[:,3:]@np.minimum(means[3:,None],h[None,:]))/cnt
    inc=u+u.T-np.diag(u)[:,None]-np.diag(u)[None,:]
    np.fill_diagonal(inc,-np.inf)
    quality=c['original_initial'][idx]
    corroboration=(h[:,None]-h[None,:])*(quality[None,:]-quality[:,None])>0
    pred,obs=measured_assignment(m,h,r['dm'],r['dw']);y=np.zeros(len(m));hit=pred>=0;y[hit]=r['dw'][pred[hit]]
    oracle=2*(h[:,None]-h[None,:])*(y[None,:]-y[:,None])/np.dot(r['dw'],r['dw'])
    np.fill_diagonal(oracle,-np.inf)
    return m,h,inc,corroboration,oracle


def grades(rows,cs,means,rules):
    frames={k:[] for k in rules}
    for r,c in zip(rows,cs,strict=True):
        m,h,inc,cor,oracle=swaps(c,r,means)
        for tag,(kind,cut,also) in rules.items():
            q=h.copy();mat=(oracle if kind=='oracle' else np.where(cor,inc,-np.inf) if also else inc)
            a,b=np.unravel_index(np.argmax(mat),mat.shape)
            exchanged=(kind!='none' and mat[a,b]>cut)
            if exchanged:q[a],q[b]=q[b],q[a]
            met=metrics(r,c,m,q,True);_,ix=measured_assignment(m,q,r['dm'],r['dw'])
            frames[tag].append(dict(key=r['key'],program=r['program'],swapped=int(exchanged),
                apex_swapped=int(exchanged and max(h[a],h[b])==1.),strong_matched_count=int(np.sum((r['dw']>=.5)&(ix>=0))),
                measured_strong_count=int((r['dw']>=.5).sum()),**met))
    out={}
    for name,items in frames.items():
        f=pd.DataFrame(items)
        out[name]=dict(**report(f),swapped=int(f.swapped.sum()),apex_swapped=int(f.apex_swapped.sum()))
        if name=='R171':parent=f
        if name!='R171':
            base=out['R171'];out[name]['comparison']=changes(base['metrics'],out[name]['metrics'])
            d=(f.groupby('key').strong_shortfall.mean()-parent.groupby('key').strong_shortfall.mean()).dropna().to_numpy()
            rng=np.random.default_rng(175);ci=np.quantile(d[rng.integers(0,len(d),(6000,len(d)))].mean(1),[.025,.975])
            out[name]['paired_shortfall_ci95']=ci.tolist()
    return out


def main():
    p,g,h=get_lock();bs=parents();weights=joblib.load(ROOT/'emission_heads.joblib');result={}
    rules={'R171':('none',0,False),'one_exchange_oracle':('oracle',0,False)}
    opts={f'learned_{t}_{control}':('learned',t,control) for t in (0.,.02,.05) for control in (False,True)}
    for split,rows in records().items():
        cs=encode(rows,bs,g,h,p);predict(cs,weights)
        alternatives=(rules|opts) if split=='calibration' else (rules|{best:opts[best]})
        result[split]=grades(rows,cs,weights[1],alternatives)
        if split=='calibration':
            s=result[split];best=min(opts,key=lambda k:(not s[k]['comparison']['passes'],s[k]['comparison']['violation'],s[k]['metrics']['strong_shortfall']))
            write('swap_lock.json',dict(model_sha256=sha(ROOT/'emission_heads.joblib'),code_sha256=sha(Path(__file__)),
                protocol_sha256=sha(ROOT/'swap_protocol.md'),chosen=best))
        print(split,best,result[split][best]['comparison'],result[split]['one_exchange_oracle']['metrics'],flush=True)
    write('swap.json',result)
if __name__=='__main__':
    with threadpool_limits(1):main()
