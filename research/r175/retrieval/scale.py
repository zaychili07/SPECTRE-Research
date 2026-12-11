"""Controlled test of the acquisition-level base height removed from ordinary project fixtures."""
import argparse
import hashlib
import json
import gzip
import os
import sys
from collections import Counter
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from threadpoolctl import threadpool_limits
import joblib

HERE=Path(__file__).resolve().parent

def sh(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def write(name,obj):
    (HERE/name).write_text(json.dumps(obj,indent=2,sort_keys=True,allow_nan=False)+'\n')

def observations(rows,bases,force_scale=None):
    from vertices import peer_index,window_max,H2O,TOL
    from translate171 import safe_peaks
    from metrics173 import measured_assignment
    periods=('20','40','60','20|40|60')
    peers=peer_index(rows)
    views=[]
    for r in rows:
        m,w=(np.asarray(v,float) for v in r['raw_wet'][0])
        good=np.isfinite(w)&(w>0)&np.isfinite(m)
        m,w=m[good],w[good];order=np.argsort(m);m,w=m[order],w[order]
        recorded=w.max()
        use=(m>10)&(m<r['wet_prec']-1.51)
        views.append((m[use],w[use]/recorded,recorded,w.sum()/recorded,
                      w[abs(m-r['wet_prec'])<=TOL].sum()/w.sum()))
    if force_scale:
        rng=np.random.default_rng(175)
        ix=np.arange(len(rows))
        for p in periods:
            idx=np.flatnonzero([r['program']==p for r in rows])
            ix[idx]=rng.permutation(idx)
        values=np.array([views[i][2] for i in ix])
    else: values=np.array([v[2] for v in views])
    cells=[]
    for i,r in enumerate(rows):
        base=bases[r.get('fold',-1)];prec=r['wet_prec']
        wm,ww=safe_peaks(r['wm'],r['ww'],prec)
        roster,xx=base.design(wm,ww,prec,r['program'])
        h=base.regressor.predict(xx).clip(0,1)**2
        m,h=safe_peaks(roster,h,prec+H2O)
        if not len(m):raise ValueError('No native emitted spectrum')
        mraw,wraw,raw,tot,surv=views[i]
        const=lambda x:np.full(len(m),float(x))
        fractions=[];magnitude=[const(np.log1p(values[i])),const(np.log1p(tot*values[i]))]
        groups=[i]+peers[i]
        for p in periods:
            js=[j for j in groups if rows[j]['program']==p]
            if not js:
                fractions.extend([const(0),const(0),const(0),const(0),const(0)])
                magnitude.extend([const(0),const(0),const(0)])
                continue
            vals=[]
            for j in js:
                w_m,w_f,_,tic,j_surv=views[j]
                direct=window_max(w_m,w_f,m)
                shift=window_max(w_m,w_f,m-H2O)
                vals.append((direct,shift,len(w_m),j_surv,values[j]/values[i]))
            fractions.extend([const(1),np.max([v[0] for v in vals],axis=0),np.max([v[1] for v in vals],axis=0),
                              const(np.mean([v[2] for v in vals])),const(np.mean([v[3] for v in vals]))])
            magnitude.extend([const(np.mean(np.log([v[4] for v in vals]))),
                         np.log1p(np.max([v[0]*v[4] for v in vals],axis=0)),
                         np.log1p(np.max([v[1]*v[4] for v in vals],axis=0))])
        select=np.searchsorted(roster,m)
        ordinary=np.column_stack([h,xx[select],const(surv),const(tot),*fractions])
        _,obs=measured_assignment(m,h,r['dm'],r['dw'])
        yt=np.zeros(len(h));keep=obs>=0;yt[obs[keep]]=r['dw'][keep]
        cells.append(dict(r=r,m=m,h=h,roster=roster,ordinary=ordinary.astype('f4'),
                          amplitude=np.column_stack(magnitude).astype('f4'),y=yt,raw=float(raw)))
    return cells

def features(c,amp):
    return np.column_stack((c['ordinary'],c['amplitude'])) if amp else c['ordinary']

def learn(cells,amp):
    count=Counter(c['r']['key'] for c in cells)
    x=np.vstack([features(c,amp) for c in cells]);y=np.concatenate([c['y'] for c in cells])
    w=np.concatenate([np.full(len(c['y']),1/(count[c['r']['key']]*np.sum(c['r']['dw']**2))) for c in cells])
    w*=1+4*(y>=.5);w/=w.mean()
    model=HistGradientBoostingRegressor(max_iter=95,learning_rate=.07,max_leaf_nodes=15,min_samples_leaf=55,
        l2_regularization=4.,early_stopping=False,random_state=175)
    return model.fit(x,y,sample_weight=w)

def pred(cells,model,amp):
    a=model.predict(np.vstack([features(c,amp) for c in cells])).clip(0,1)
    return np.split(a,np.cumsum([len(c['h']) for c in cells])[:-1])

def grade(cells,learned,policy):
    from metrics173 import cell_metrics
    from study import summarize
    results=[]
    for i,c in enumerate(cells):
        h=c['h'];r=c['r']
        if policy:
            blend,factor,apex=policy
            h=(1-blend)*h+blend*(learned[i]*factor).clip(0,1)
            h=h.copy();winner=np.argmax(c['h'] if apex=='parent' else h)
            h[winner]=1.
        if not np.isclose(h.max(),1.): raise ValueError('Unanchored base height')
        y=cell_metrics(c['m'],h,r['dm'],r['dw'],c['roster'])
        results.append(dict(key=r['key'],program=r['program'],**y))
    f=pd.DataFrame(results)
    return summarize(f),f

def paired(f,g):
    fields=['strong_shortfall','nsse','false_intensity','cosine']
    a=f.groupby('key')[fields].mean();b=g.groupby('key')[fields].mean()
    out={}
    for k in fields:
        v=(a[k]-b[k]).dropna().to_numpy()
        ix=np.random.default_rng(175).integers(len(v),size=(6000,len(v)))
        out[k]=dict(donors=len(v),delta=float(v.mean()),ci95=np.quantile(v[ix].mean(1),[.025,.975]).tolist())
    return out

def main():
    parser=argparse.ArgumentParser();parser.add_argument('r174',type=Path);args=parser.parse_args()
    sys.path.insert(0,str(args.r174.resolve()))
    from study import load_rows,parents,partition,changes
    b=parents();rows=load_rows('train')
    fit=[r for r in rows if partition(r)];cal=[r for r in rows if not partition(r)]
    cs=observations(fit,b);models=[learn(cs,False),learn(cs,True)]
    joblib.dump(models,HERE/'models.joblib',compress=3)
    result={'source_sha':{p:sh(args.r174/'inputs'/(p+'.json.gz')) for p in ['train','historical','dev']},
         'fit_molecules':len({r['key'] for r in fit}),'fit_scans':len(fit)}
    qs=observations(cal,b);base,_=grade(qs,None,None);y=pred(qs,models[1],True);options=[]
    for blend in (.25,.5,.75):
        for scale in (1.,1.5):
            for apex in ('parent','free'):
                opt=(blend,scale,apex);m,_=grade(qs,y,opt)
                co=changes(base,m);options.append(dict(policy=opt,means=m,**co))
    best=min(options,key=lambda o:(not o['passes'],o['violation'],o['means']['nsse']))
    policy=best['policy']
    write('lock.json',{'policy':policy,'protocol_sha256':sh(HERE/'protocol.md'),'code_sha256':sh(Path(__file__)),
                       'models_sha256':sh(HERE/'models.joblib'),'calibration_choices':options})
    for name,rows in [('internal',cal),('historical',load_rows('historical')),('clean_dev',[r for r in load_rows('dev') if r['key']!='HVKAFWVJCVJLRM'])]:
        cs=observations(rows,b); decoy=observations(rows,b,True)
        means={};frames={}
        for arm,model,extra,inp in [('parent',None,False,cs),('scale_free',models[0],False,cs),
                  ('amplitude',models[1],True,cs),('permuted',models[1],True,decoy)]:
            est=pred(inp,model,extra) if model is not None else None
            means[arm],frames[arm]=grade(inp,est,policy if model is not None else None)
        for arm,f in frames.items():f['arm']=arm
        pd.concat(frames.values()).to_csv(HERE/(name+'_cells.csv.gz'),index=False,compression={'method':'gzip','mtime':0})
        result[name]=dict(molecules=len({r['key'] for r in rows}),scans=len(rows),means=means,
           raw_amplitude_quantiles=np.quantile([c['raw'] for c in cs],[0,.1,.5,.9,1]).tolist(),
           paired_vs_parent=paired(frames['amplitude'],frames['parent']),
           paired_vs_scale_free=paired(frames['amplitude'],frames['scale_free']),
           paired_vs_permuted=paired(frames['amplitude'],frames['permuted']),
           gate=changes(means['parent'],means['amplitude']))
        print(name,result[name]['gate'],flush=True)
    write('scale_results.json',result)

if __name__=='__main__':
    with threadpool_limits(limits=1):main()
