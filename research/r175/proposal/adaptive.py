import argparse
from collections import Counter
from pathlib import Path
import sys
import joblib
import numpy as np
from threadpoolctl import threadpool_limits
from sklearn.ensemble import HistGradientBoostingClassifier
import proposals as engine
from proposals import Bank,near,nom,complement,quantity,evaluate,save,sha,zipped,HERE,TOL,H2O


def roster(rows,bank,bs,gaps,heads,policy):
    from study import components
    from mechanism import initial_score
    from vertices import raw_view,peer_index,window_max
    cs=components(rows,bs,gaps,heads);views=[raw_view(r) for r in rows];peers=peer_index(rows);result=[]
    for i,(r,c,(don,sim)) in enumerate(zip(rows,cs,bank.nearest(rows,'replay','true'),strict=True)):
        ix=np.flatnonzero(~c['old_allowed']);existing_scores=initial_score(c,policy);idx=ix[np.argsort(-existing_scores[ix],kind='stable')]
        extra=c['m'][idx];v=views[i];others=[views[j] for j in peers[i]];cp=complement(r,v,others)
        raw=bank.predictions(r,don,sim);new,family,univ=nom(raw,cp,c['m'],r['wet_prec'],128)
        m=np.r_[extra,new];at=len(extra);n=len(m);prec=r['wet_prec']
        def pad(x):return np.r_[x,np.zeros(len(new))]
        features=[np.full(n,prec),m,m/prec,prec+H2O-m,np.full(n,float(r['program'].split('|')[0])),
            np.full(n,float(r['program'].split('|')[-1])),np.full(n,len(others)),np.full(n,len(v[0])),
            pad(c['prob'][idx]),pad(c['amp'][idx]),pad(c['strong'][idx]),pad(existing_scores[idx]),
            np.r_[np.log1p(np.arange(at)),np.zeros(len(new))],np.r_[np.zeros(at),np.log1p(np.arange(len(new)))],
            np.r_[np.ones(at),np.zeros(len(new))],np.r_[np.full(at,-1),family]]
        offsets=[0,-H2O,H2O,-17.02655,17.02655,-27.994915,27.994915]
        for d in offsets:
            features.append(window_max(v[0],v[1],m+d))
            features.append(np.maximum.reduce([window_max(z[0],z[1],m+d) for z in others]) if others else np.zeros(n))
        for d in [0,H2O]:
            features.append(window_max(v[0],v[1],prec+d+1.0072764666-m))
        for shifted in (False,True):
            z=[]
            for j in don:
                dm,dw,dp=bank.dry[j]
                base=dm+(prec+H2O-dp) if shifted else dm
                so=np.argsort(base)
                z.append(window_max(base[so],dw[so],m))
            heights=np.array(z);weighted=np.maximum(sim,1e-5)**4
            features.extend([(heights>0).sum(0),(heights>=.5**1.5).sum(0),heights.max(0),
                (heights*weighted[:,None]).sum(0)/max(weighted.sum(),1e-15),
                np.where(heights>0,sim[:,None],0).max(0),heights[:4].max(0)])
        result.append(dict(old=c['old'],all=c['m'],extra=extra,new=new,m=m,family=family,universe=np.unique(univ),
            features=np.column_stack(features).astype('f4'),donors=[bank.rows[j]['key'] for j in don]))
    return result


def fit_on(rows,cells):
    from vertices import targets
    counts=Counter(r['key'] for r in rows);xs=[];ys=[];ws=[]
    for r,c in zip(rows,cells,strict=True):
        ok=~near(np.sort(c['old']),r['dm']);m=r['dm'][ok];h=r['dw'][ok]
        y=targets(c['m'],m,h) if len(m) else np.zeros(len(c['m']))
        xs.append(c['features']);ys.append(y);ws.append(np.full(len(y),1/counts[r['key']]))
    x=np.vstack(xs);y=np.concatenate(ys);w=np.concatenate(ws);w/=w.mean()
    mod=[]
    for z in (y>=.5,y>0):
        cf=HistGradientBoostingClassifier(max_iter=110,max_leaf_nodes=20,min_samples_leaf=80,learning_rate=.07,l2_regularization=4.,
                                          early_stopping=False,random_state=175)
        mod.append(cf.fit(x,z,sample_weight=w))
    return mod,dict(rows=len(x),features=x.shape[1],strong=int((y>=.5).sum()),any=int((y>0).sum()))


def predict(cells,models):
    raw=np.vstack([c['features'] for c in cells]);s=models[0].predict_proba(raw)[:,1]+.1*models[1].predict_proba(raw)[:,1]
    offset=0;result=[]
    for c in cells:
        use=c['m'];n=len(use);old=len(c['extra']);score=s[offset:offset+n];offset+=n
        rank=np.lexsort((np.arange(n),-score));ix=[];nadded=0
        for j in rank:
            if len(ix)==old:break
            if j>=old:
                if nadded>=32:continue
                nadded+=1
            ix.append(j)
        ix=np.array(ix,int);new=ix[ix>=old]-old;displaced=np.flatnonzero(~np.isin(np.arange(old),ix))
        result.append(dict(added=c['new'][new],family=c['family'][new],universe=c['universe'],
            donors=c['donors'],roster=np.sort(np.r_[c['old'],use[ix]]),displaced=c['extra'][displaced]))
        assert len(result[-1]['roster'])==len(c['all'])
    return result


def run(base):
    sys.path.insert(0,str(base))
    from study import raw_view,peer_index,load_rows,parents,get_lock,partition
    engine.raw_view=raw_view;engine.peer_index=peer_index
    p,g,h=get_lock();bs=parents();tr=load_rows('train')
    train=[r for r in tr if partition(r)];cal=[r for r in tr if not partition(r)]
    bank=Bank(train);cs=roster(train,bank,bs,g,h,p);model,training=fit_on(train,cs);del cs
    joblib.dump(model,HERE/'adaptive_model.joblib',compress=3)
    save(HERE/'adaptive_fit_lock.json',dict(training=training,sha256={name:sha(HERE/name) for name in
        ('adaptive_protocol.md','adaptive.py','adaptive_model.joblib','proposals.py','fit_lock.json')}))
    results={}
    for name in ('calibration','historical','clean_dev'):
        rows=cal if name=='calibration' else load_rows('historical') if name=='historical' else [r for r in load_rows('dev') if r['key']!='HVKAFWVJCVJLRM']
        cs=roster(rows,bank,bs,g,h,p);pr=predict(cs,model)
        lock=engine.save_predictions(name+'_adaptive',rows,cs,pr)
        # Common evaluator expects displaced extra vertices to occupy the end of the input priority vector.
        for c,z in zip(cs,pr,strict=True):
            d=z['displaced'];c['extra']=np.r_[c['extra'][~np.isin(c['extra'],d)],d]
        result,logs=evaluate(rows,cs,pr)
        result['prediction_sha256']=lock;result['screen_2pp']=result['macro_strong_delta']>=.02 and result['counts']['r175_any']>=result['counts']['r174_any']
        results[name]=result;save(HERE/'adaptive_results.json',results);zipped(HERE/(name+'_adaptive_strong_cases.json.gz'),logs)
        print(name,result,flush=True)
        if name=='calibration' and (result['macro_strong_delta']<=0 or result['counts']['r175_any']<result['counts']['r174_any']):break

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('r174',type=Path)
    with threadpool_limits(1):run(p.parse_args().r174.resolve())
