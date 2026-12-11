"""Use the stepped wet acquisition to estimate the relative single-energy yields; assign the same height budget."""
from collections import Counter
from pathlib import Path
import csv
import gzip
import hashlib
import json
import os
import sys
import joblib
import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment,nnls
from sklearn.ensemble import HistGradientBoostingClassifier
from threadpoolctl import threadpool_limits
from oracle import ROOT,records,report,write,stats
from study import get_lock,parents,load_rows,partition,designs,output,metrics,summarize,changes
from vertices import TOL,H2O,peer_index,window_max,targets
from metrics173 import measured_assignment
from mechanism import initial_score

PROG=('20','40','60','20|40|60')
BANDS=np.array([0.00000000001,.1,.5,.8,.99999999])
BASE=Path(sys.modules['study'].__file__).resolve().parent


def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def view(r):
    m,w=(np.asarray(a) for a in r['raw_wet'][0])
    ok=np.isfinite(m)&np.isfinite(w)&(w>0)&(m>10)
    order=np.argsort(m[ok],kind='stable');m=m[ok][order];w=w[ok][order]
    return m,w/w.sum()


def group_shape(views):
    present=np.array([bool(v) for v in views])
    fixed=np.flatnonzero(present[:3]);weights=np.zeros(3)
    if len(fixed):weights[fixed]=1/len(fixed)
    equal=weights.copy()
    can=bool(present[3] and len(fixed)>=2);residual=0.
    if can:
        masses=np.unique(np.concatenate([v[0] for v in views if v is not None]))
        # One anchor per tolerance-width group; use the strongest measured fragment at each anchor.
        kept=[];j=0
        while j<len(masses):
            e=np.searchsorted(masses,masses[j]+TOL,side='right')
            kept.append(np.median(masses[j:e]));j=e
        centers=np.array(kept)
        x=np.column_stack([window_max(*views[k],centers) for k in fixed]);y=window_max(*views[3],centers)
        ww=1/np.maximum(.01,np.maximum(y,x.max(1)))**.25
        # Nonnegative fit with weak exchangeable shrinkage and a scale-compatibility term.
        a,b=nnls(np.vstack([x*ww[:,None],.035*np.eye(len(fixed)),.4*np.ones((1,len(fixed)))]),
                 np.r_[y*ww,.035*equal[fixed],.4])
        if sum(a)>0:weights[fixed]=a/a.sum()
        residual=float(np.linalg.norm(y-x@weights[fixed])/max(np.linalg.norm(y),1.e-8))
    return present,weights,equal,min(residual,5.),can


def relation_obs(c,views,delta):
    m=c['m'];q=m[:,None]-delta
    obs=np.stack([window_max(*v,q) if v else np.zeros_like(q) for v in views])
    # Compare each candidate's immediate m/z window with nearby off-mass windows.
    flank=np.stack([.5*(window_max(*v,q+.08)+window_max(*v,q-.08)) if v else np.zeros_like(q) for v in views])
    return obs,flank


def augment(c,views,delta):
    obs,flank=relation_obs(c,views,delta);available,w,even,residual,can=group_shape(views)
    def features(a):
        weighted=obs[:3]*a[:,None,None]
        mix=weighted.sum(0);unc=abs(obs[3]-mix)
        slope=weighted[2]-weighted[0];center=weighted[1]-(weighted[0]+weighted[2])/2
        extra=[np.sqrt(mix),np.sqrt(obs[3]),np.sign(slope)*np.sqrt(abs(slope)),
            np.sign(center)*np.sqrt(abs(center)),np.sign(obs[3]-mix)*np.sqrt(unc),
            np.sqrt(np.maximum(0,mix-(flank[:3]*a[:,None,None]).sum(0)))]
        # Computed residual belongs to the condition's own fitted or control weights.
        if can:
            features_error=unc.mean(0)
        else:
            features_error=np.zeros(len(delta))
        metadata=np.r_[available,a,can,np.mean(features_error)]
        return np.column_stack([c['x'],*extra,np.broadcast_to(metadata,(len(mix),len(metadata))) ]).astype('f4')
    return features(w),features(even),dict(bridge=can,fit_residual=residual,weights=w.tolist(),even=even.tolist())


def encode(rows,bases,gaps,heads,policy):
    cells=list(designs(rows,bases,gaps));original=np.vstack([c['x'] for c in cells])
    estimators=np.column_stack([heads[0].predict(original),heads[1].predict(original),heads[2].predict_proba(original)[:,1]])
    groups=peer_index(rows);views=[view(r) for r in rows]
    delta=np.r_[0,H2O,-H2O,17.026549,27.994915,43.989829,gaps[:8,0]]
    at=0
    for i,(r,c) in enumerate(zip(rows,cells,strict=True)):
        v=[None]*4
        for j in [i,*groups[i]]:
            k=PROG.index(rows[j]['program'])
            if v[k] is not None:raise ValueError('Ambiguous repeated source program')
            v[k]=views[j]
        c['full'],c['even'],c['bridge']=augment(c,v,delta)
        q=estimators[at:at+len(c['m'])];at+=len(q);c.pop('x')
        c.update(amp=np.clip(q[:,0],0,1),strong=np.clip(q[:,1],0,1),prob=q[:,2])
        c['base_mz'],c['base_h']=output(c,r['wet_prec'],policy)
        c['orig']=np.zeros(len(c['m']));c['orig'][np.searchsorted(c['m'],c['base_mz'])]=c['base_h']
        c['original_initial']=initial_score(c,policy)
    return cells


def learn(rows,cs):
    X=[];Y=[];mass=[];w=[];counts=Counter(r['key'] for r in rows)
    for r,c in zip(rows,cs,strict=True):
        label=targets(c['m'],r['dm'],r['dw'])
        y=np.searchsorted(BANDS,label,side='right')
        for kind,alpha in [('full',.8),('even',.2)]:
            X.append(c[kind]);Y.append(y);mass.append(label)
            w.append(np.full(len(y),alpha/(counts[r['key']]*len(y))))
    x=np.vstack(X);y=np.concatenate(Y);z=np.concatenate(mass);weight=np.concatenate(w);weight/=weight.mean()
    model=HistGradientBoostingClassifier(max_iter=76,learning_rate=.09,max_leaf_nodes=15,min_samples_leaf=55,
        early_stopping=False,random_state=175,l2_regularization=2.)
    model.fit(x,y,sample_weight=weight)
    means=np.array([np.average(z[y==k],weights=weight[y==k]) for k in range(6)])
    print('fitted vertices',len(x),'dimensions',x.shape[1],flush=True)
    return model,means


def predict(cs,weights):
    model,means=weights
    for ab in ('full','even'):
        x=np.vstack([c.pop(ab) for c in cs])
        pred=model.predict_proba(x);start=0
        for c in cs:
            n=len(c['m']);c[ab]=pred[start:start+n];start+=n


def decide(c,pr,means,anchor,fixed=False):
    mz=c['m'];order=np.argsort(-c['base_h'],kind='stable');hs=c['base_h'][order]
    p=pr;eh=p@means
    strength=p[:,3:].sum(1)
    total=max(1.,sum(eh));energy=max(1.,sum(p@(means**2)));nstrong=max(1.,sum(strength))
    # Candidate-independent costs for the complete height multiset cancel from every assignment.
    base=(2*eh+2*anchor*c['orig'])/energy-p[:,0]/total
    utility=base[:,None]*hs+2.*(p[:,3:]@np.minimum(means[3:,None],hs[None,:]))/nstrong
    eligible=np.flatnonzero(c['orig']>0) if fixed else np.arange(len(mz))
    chosen,slot=linear_sum_assignment(-utility[eligible]);ix=eligible[chosen]
    si=np.argsort(mz[ix])
    # Also obtain full ranks for the candidate-specific expected utility of an opening at the observed cutoff height.
    cut=utility[:,-1]
    return mz[ix[si]],hs[slot[si]],cut


def grade(rows,cs,means,arm,anchor=0,fixed=False):
    frame=[]; pairs=[];traces=[];bridge=[];comparison_files={}
    for r,c in zip(rows,cs,strict=True):
        if arm in ('R171','R174'):
            m,h=output(c,r['wet_prec']) if arm=='R171' else (c['base_mz'],c['base_h'])
            score=c['original_initial']
        else:
            m,h,score=decide(c,c[arm],means,anchor,fixed)
        met=metrics(r,c,m,h,True);_,match=measured_assignment(m,h,r['dm'],r['dw'])
        met['strong_matched_count']=int(np.sum((match>=0)&(r['dw']>=.5)))
        met['measured_strong_count']=int(sum(r['dw']>=.5))
        frame.append(dict(key=r['key'],program=r['program'],**met))
        if c['bridge']['bridge']:bridge.append(c['bridge']['fit_residual'])
        sf=(r['dw']>=.5);auth=np.abs(r['dm'][:,None]-c['m'])<=TOL
        reach=auth.any(1);old=(np.abs(r['dm'][:,None]-c['old'])<=TOL).any(1)
        _,oldmatch=measured_assignment(c['base_mz'],c['base_h'],r['dm'],r['dw'])
        oldorder=np.argsort(-c['original_initial'],kind='stable');rank=np.empty(len(oldorder),int);rank[oldorder]=np.arange(1,len(rank)+1)
        for j in np.flatnonzero(sf&reach&~old&(oldmatch<0)):
            hit=np.flatnonzero(auth[j]);candidate=hit[np.argmin(rank[hit])]
            choices=np.flatnonzero((abs(rank-rank[candidate])<=5)&~c['old_allowed']&~auth.any(0))
            control=None
            if len(choices):
                k=choices[np.lexsort((c['m'][choices],abs(c['m'][choices]-c['m'][candidate]),abs(rank[choices]-rank[candidate])))[0]]
                control=float(c['m'][k]);value=.5+.5*np.sign(score[candidate]-score[k])
                probval=None if arm in ('R171','R174') else .5+.5*np.sign(c[arm][candidate,3:].sum()-c[arm][k,3:].sum())
                pairs.append((r['key'],float(value),None if probval is None else float(probval)))
            traces.append(dict(key=r['key'],program=r['program'],measured_mz=float(r['dm'][j]),mz=float(c['m'][candidate]),
                original_rank=int(rank[candidate]),bridge_available=c['bridge']['bridge'],control_mz=control,emitted=bool(match[j]>=0),
                new_height=0. if match[j]<0 else float(h[match[j]]),
                strong_probability=None if arm in ('R171','R174') else float(c[arm][candidate,3:].sum())))
    def credit(p,idx):
        d=pd.DataFrame([(k,line[idx]) for line in p for k in [line[0]] if line[idx] is not None],columns=['key','win'])
        if d.empty:return None
        grouped=d.groupby('key').win.agg(['sum','count']).to_numpy();rng=np.random.default_rng(175)
        a=grouped[rng.integers(0,len(grouped),(5000,len(grouped)))].sum(1)
        return dict(pairs=len(d),molecules=len(grouped),credit=float(d.win.mean()),ci95=np.quantile(a[:,0]/a[:,1],[.025,.975]).tolist())
    f=pd.DataFrame(frame);out=report(f)
    out.update(bridge_cells=len(bridge),median_bridge_relative_l2_error=float(np.median(bridge)) if bridge else None,
               selected_misses=len(traces),selected_misses_on_bridge=sum(v['bridge_available'] for v in traces),
               misses_recovered=sum(v['emitted'] for v in traces),utility_credit=credit(pairs,1),probability_credit=credit(pairs,2))
    return out,f,traces


def main():
    policy,gaps,heads=get_lock();bs=parents();d=records();train=[r for r in load_rows('train') if partition(r)]
    weights=learn(train,encode(train,bs,gaps,heads,policy))
    cpath=ROOT/'emission_heads.joblib';joblib.dump(weights,cpath,compress=3)
    out={}
    for split,rows in d.items():
        cs=encode(rows,bs,gaps,heads,policy);predict(cs,weights);means=weights[1]
        parent,_,_=grade(rows,cs,means,'R171');orig,_,_=grade(rows,cs,means,'R174')
        if split=='calibration':
            opts=[]
            for guard in (.25,1.,4.):
                for fixed in (False,True):
                    candidate,_,_=grade(rows,cs,means,'full',guard,fixed)
                    result=changes(parent['metrics'],candidate['metrics'])
                    count=orig['counts'];use=candidate['counts']
                    selected=(use['n_new_emitted_strong']>=max(2*count['n_new_emitted_strong'],count['n_new_emitted_strong']+3)
                              and use['strong_matched_count']>=count['strong_matched_count'])
                    opts.append(dict(anchor=guard,fixed=fixed,counts=use,comparison=result,selection=selected))
            best=min(opts,key=lambda x:(not x['comparison']['passes'],x['comparison']['violation'],x['comparison']['deltas']['strong_shortfall']))
            guard,fixed=best['anchor'],best['fixed']
            write('lock.json',dict(model_sha=sha(cpath),code_sha=sha(Path(__file__)),protocol_sha=sha(ROOT/'protocol.md'),
                base_lock_sha=sha(BASE/'results/prediction_lock.json'),selected=best,options=opts))
        entry=dict(R171=parent,R174=orig)
        for arm in ('full','even'):
            facts,frame,traces=grade(rows,cs,means,arm,guard,fixed)
            facts['comparison']=changes(parent['metrics'],facts['metrics']);entry[arm]=facts
            if split=='clean':pd.DataFrame(traces).to_csv(ROOT/(arm+'_77.csv.gz'),index=False,compression={'method':'gzip','mtime':0})
            if arm=='full':frame.to_csv(ROOT/(split+'_cells.csv.gz'),index=False,compression={'method':'gzip','mtime':0})
        out[split]=entry
        print(split,guard,fixed,entry['full']['comparison'],entry['full']['counts'],entry['full']['utility_credit'],flush=True)
    write('emission_results.json',out)

if __name__=='__main__':
    with threadpool_limits(1):main()
