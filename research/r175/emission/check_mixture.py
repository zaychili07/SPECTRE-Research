"""Use disjoint recorded m/z anchors to check the physical bridge against an equal mixture."""
import hashlib
import json
import numpy as np
import pandas as pd
from scipy.optimize import nnls
from threadpoolctl import threadpool_limits
from oracle import ROOT,records,write
from emission import PROG,view
from vertices import peer_index,TOL,window_max


def weight(x,y):
    n=x.shape[1]
    a=1/np.maximum(.01,np.maximum(y,x.max(1)))**.25
    w,_=nnls(np.vstack((x*a[:,None],.035*np.eye(n),.4*np.ones((1,n)))),
            np.r_[y*a,.035*np.full(n,1/n),.4])
    return w/w.sum() if w.sum()>0 else np.full(n,1/n)


def assess(rows):
    peers=peer_index(rows);views=[view(r) for r in rows];results=[]
    for i,r in enumerate(rows):
        if r['program']!='20|40|60':continue
        ix=[j for j in peers[i] if rows[j]['program'] in PROG[:3]]
        if len(ix)<2:continue
        xs=[views[j] for j in ix];stepped=views[i];m=np.unique(np.concatenate([s[0] for s in [*xs,stepped]]))
        cs=[];k=0
        while k<len(m):
            stop=np.searchsorted(m,m[k]+TOL,side='right');cs.append(np.median(m[k:stop]));k=stop
        cs=np.array(cs);X=np.column_stack([window_max(*s,cs) for s in xs])
        y=window_max(*stepped,cs);base=np.full(len(ix),1/len(ix))
        # Make the split from mass alone, never from any peak heights.
        fold=np.array([hashlib.blake2b(str(round(v/.05)).encode(),digest_size=1).digest()[0]%2 for v in cs])
        if (np.bincount(fold,minlength=2)<6).any():continue
        pred=np.zeros(len(y))
        for j in (0,1):
            held=fold==j; w=weight(X[~held],y[~held]);pred[held]=X[held]@w
        den=y@y;observed=weight(X,y)
        results.append(dict(key=r['key'],energy_scans=len(xs),anchors=len(y),
            even_nsse=float(np.sum((X@base-y)**2)/den),out_of_anchor_nsse=float(np.sum((pred-y)**2)/den),
            all_anchor_fit_nsse=float(np.sum((X@observed-y)**2)/den)))
    f=pd.DataFrame(results);assert not f.key.duplicated().any()
    d=f.out_of_anchor_nsse-f.even_nsse;rg=np.random.default_rng(175);b=rg.choice(d,(6000,len(d))).mean(1)
    return dict(molecules=len(f),mean_even=f.even_nsse.mean(),mean_fit_scored_held_peaks=f.out_of_anchor_nsse.mean(),
        mean_fit_scored_same_peaks=f.all_anchor_fit_nsse.mean(),median_delta=d.median(),
        improved=int((d<0).sum()),paired_mean_delta=d.mean(),ci95=np.quantile(b,[.025,.975]).tolist())


if __name__=='__main__':
    with threadpool_limits(1):
        out={name:assess(rows) for name,rows in records().items()}
        write('energy_anchor_validation.json',out)
        print(out,flush=True)
