"""R175 matched-capacity mass vertex study. Pass the unpacked R174 replay directory."""
import argparse
from collections import Counter,defaultdict
import gzip
import hashlib
import json
import math
from pathlib import Path
import sys

import numpy as np
from scipy import sparse
from scipy.sparse.csgraph import maximum_bipartite_matching
from threadpoolctl import threadpool_limits

HERE=Path(__file__).resolve().parent
H2O=18.010564684;H=1.0072764666;TOL=.018
PROGRAMS=('20','40','60','20|40|60')


def sha(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def save(p,data):
    p.write_text(json.dumps(data,indent=2,sort_keys=True,allow_nan=False)+'\n')


def zipped(p,data):
    with gzip.GzipFile(str(p),'wb',mtime=0) as f:f.write(json.dumps(data,separators=(',',':')).encode())


def wet_features(rows):
    out=[]
    for r in rows:
        m,w,_=raw_view(r)
        take=np.argsort(-w,kind='stable')[:80];m=m[take];w=w[take]
        vals={}
        for family,values in enumerate((m,r['wet_prec']-m)):
            for phase,offset in enumerate((0.,.5)):
                ix=np.floor(values/.025+offset).astype(int)*4+2*family+phase
                for k,a in zip(ix,np.sqrt(w)):
                    vals[int(k)]=max(vals.get(int(k),0),float(a))
        out.append(vals)
    return out


class Bank:
    def __init__(self,train):
        self.rows=train;tokens=wet_features(train);n=len(tokens)
        df=Counter(k for v in tokens for k in v)
        self.columns={k:(i,min(4.,math.log1p(n/(1+d)))) for i,(k,d) in enumerate(sorted(df.items()))}
        self.vec=self.encode(tokens)
        self.inds=defaultdict(list);self.by_id={};self.sham={}
        for i,r in enumerate(train):
            self.inds[r['program']].append(i)
            key=(r['key'],r['program'])
            if key in self.by_id:raise ValueError('Ambiguous repeated donor condition')
            self.by_id[key]=i
        for prog,ix in self.inds.items():
            ix=np.array(ix);self.inds[prog]=ix
            so=sorted(ix,key=lambda j:(train[j]['wet_prec'],train[j]['key']))
            # One reproducible derangement per local precursor-mass block; avoid trivial fixed points.
            for block in np.array_split(so,max(1,int(np.ceil(len(so)/20)))):
                for j,k in zip(block,np.roll(block,max(1,len(block)//2))):self.sham[j]=k
        self.dry=[]
        for r in train:
            top=np.argsort(-r['dw'],kind='stable')[:16]
            self.dry.append((r['dm'][top],r['dw'][top]**1.5,r['dry_prec']))
    def encode(self,tokens):
        ptr=[0];ix=[];val=[]
        for t in tokens:
            for k,v in t.items():
                if k not in self.columns:continue
                i,idf=self.columns[k];ix.append(i);val.append(idf*v)
            ptr.append(len(ix))
        mat=sparse.csr_matrix((np.array(val,np.float32),ix,ptr),shape=(len(tokens),len(self.columns)))
        norm=np.sqrt(mat.multiply(mat).sum(axis=1)).A1
        return sparse.diags(1/np.maximum(norm,1e-6))@mat
    def nearest(self,rows,split,mode):
        sim=(self.encode(wet_features(rows))@self.vec.T).toarray()
        qr={(r['key'],r['program']):i for i,r in enumerate(rows)}
        qpeers=peer_index(rows)
        for i,r in enumerate(rows):
            inds=self.inds[r['program']]
            allowed=np.array([self.rows[j]['scaffold']!=r['scaffold'] and self.rows[j]['key']!=r['key'] for j in inds])
            inds=inds[allowed]; dist=np.array([abs(self.rows[j]['wet_prec']-r['wet_prec']) for j in inds])
            if mode=='mass':
                sims=1/(1+dist/10);rank=np.lexsort((inds,dist))
            else:
                current=sim[i,inds].astype(float);pr=current.copy();num=np.ones(len(inds))
                for qi in qpeers[i]:
                    prog=rows[qi]['program']
                    ri=np.array([self.by_id.get((self.rows[j]['key'],prog),-1) for j in inds])
                    ok=np.flatnonzero(ri>=0)
                    ok=ok[np.array([abs(self.rows[ri[k]]['wet_prec']-self.rows[inds[k]]['wet_prec'])<=TOL for k in ok],bool)]
                    if len(ok):
                        pr[ok]+=sim[qi,ri[ok]];num[ok]+=1
                sims=.6*current+.4*pr/num;rank=np.lexsort((inds,dist,-sims))
            use=rank[:24];donors=inds[use]
            if mode=='shuffled':
                donors=np.array([self.sham[j] for j in donors])
                # No target in nominal or permuted bank, including during internal fit selection.
                keep=[k for k,j in enumerate(donors) if self.rows[j]['scaffold']!=r['scaffold'] and self.rows[j]['key']!=r['key']]
                use,donors=use[keep],donors[keep]
            yield donors,np.maximum(sims[use],1e-5)
    def predictions(self,r,donors,sim):
        values=[];weights=[];family=[]
        for j,s in zip(donors,sim):
            m,w,prec=self.dry[j]
            # No query intact measurements enter this projection.
            values.extend([m,m+(r['wet_prec']+H2O-prec)])
            weights.extend([w*s**4,w*s**4])
            family.extend([np.full(len(w),0),np.full(len(w),1)])
        return tuple(np.concatenate(x) for x in (values,weights,family))


def near(sorted_centers,mz):
    if not len(sorted_centers):return np.zeros(len(mz),bool)
    p=np.searchsorted(sorted_centers,mz)
    return (abs(sorted_centers[np.maximum(0,p-1)]-mz)<=TOL)|(abs(sorted_centers[np.minimum(p,len(sorted_centers)-1)]-mz)<=TOL)


def nom(raw,complement,baseline,prec,limit=64):
    """Independent empirical m/z votes around each measured/translated training center."""
    v,w,f=raw
    if complement is not None:
        cm,cw,cf=complement
        # Scale each source's total weight before combination, then score local mass support.
        w=w/(w.sum() or 1);cw=.25*cw/(cw.sum() or 1)
        v=np.r_[v,cm];w=np.r_[w,cw];f=np.r_[f,cf]
    ok=(v>10)&(v<prec+H2O-1.51)&(~near(baseline,v))
    v,w,f=v[ok],w[ok],f[ok]
    order=np.argsort(v,kind='stable');v,w,f=v[order],w[order],f[order]
    if not len(v):return np.array([]),np.array([],int),v
    a=np.searchsorted(v,v-TOL);b=np.searchsorted(v,v+TOL,side='right')
    cp=np.r_[0,np.cumsum(w)];support=cp[b]-cp[a]
    order=np.lexsort((v,-w,-support));use=[]
    for k in order:
        if all(abs(v[k]-v[j])>TOL for j in use):
            use.append(k)
            if len(use)>=limit:break
    return v[use],f[use],v


def complement(r,view,peer_views):
    m,w,_=view;prec=r['wet_prec']
    vals=[];weights=[]
    for q,s in [(view,1.)]+[(v,.5/max(len(peer_views),1)) for v in peer_views]:
        mm,ww,_=q;ix=np.argsort(-ww,kind='stable')[:24]
        for dx in (0.,H2O):
            vals.append(prec+dx+H-mm[ix]);weights.append(s*np.sqrt(ww[ix]))
    v,w=np.concatenate(vals),np.concatenate(weights)
    return v,w,np.full(len(v),2,int)


def prep(rows,bs,gaps,heads,policy):
    cells=components(rows,bs,gaps,heads);views=[raw_view(r) for r in rows];peers=peer_index(rows)
    records=[]
    for r,c,v,peer in zip(rows,cells,views,peers,strict=True):
        idx=np.flatnonzero(~c['old_allowed'])
        priority=initial_score(c,policy)
        extra=c['m'][idx[np.argsort(-priority[idx],kind='stable')]]
        rec=dict(old=c['old'],extra=extra,all=c['m'],complement=complement(r,v,[views[j] for j in peer]))
        records.append(rec)
    return records


def quantity(roster,r):
    m=r['dm'];strong=r['dw']>=.5;hit=near(np.sort(roster),m)
    return hit,hit&strong


def generate(bank,rows,cells,split,settings,mode='true'):
    result={s:[] for s in settings}
    for r,c,(donors,sim) in zip(rows,cells,bank.nearest(rows,split,mode),strict=True):
        cached={}
        for n,comp,q in settings:
            if (n,comp) not in cached:
                raw=bank.predictions(r,donors[:n],sim[:n])
                cached[n,comp]=nom(raw,c['complement'] if comp else None,c['all'],r['wet_prec'])
            new,family,possible=cached[n,comp]
            take=min(len(c['extra']),q,len(new))
            # sha/portable records store allowed masses, and diagnostic access to full generation at grading.
            rec=dict(added=new[:take],family=family[:take],roster=np.sort(np.r_[c['old'],c['extra'][:len(c['extra'])-take],new[:take]]),
                universe=np.unique(possible),donors=[bank.rows[j]['key'] for j in donors[:n]])
            assert len(rec['roster'])==len(c['all'])
            result[n,comp,q].append(rec)
    return result


def sample_ci(keys,scaffolds,values):
    # Molecules are equally weighted; resample the scaffolds that contain those molecular aggregates.
    by=defaultdict(list)
    for k,s,v in zip(keys,scaffolds,values):by[s].append(v)
    groups=np.array([(sum(x),len(x)) for x in by.values()]);rng=np.random.default_rng(175)
    boot=groups[rng.integers(0,len(groups),(4000,len(groups)))].sum(1)
    return np.quantile(boot[:,0]/boot[:,1],[.025,.975]).tolist()


def evaluate(rows,cells,pred,detailed=True):
    counts=Counter();donor=defaultdict(list);sc={};traces=[]
    for r,c,pr in zip(rows,cells,pred,strict=True):
        m=r['dm'];y=r['dw'];strong=y>=.5;nstrong=int(sum(strong));c0,_=quantity(c['old'],r);b,_=quantity(c['all'],r);p,_=quantity(pr['roster'],r)
        add=pr['added'];total=len(add);a=near(np.sort(add),m);op=near(pr['universe'],m)
        gain=p&~b;loss=b&~p
        counts.update(dict(scans=1,total_measured=len(m),strong=nstrong,original_R171_strong=int(sum(c0&strong)),R174_strong=int(sum(b&strong)),
            R175_strong=int(sum(p&strong)),uncovered_R174=int(sum(~b&strong)),uncovered_R175=int(sum(~p&strong)),
            gained_strong=int(sum(gain&strong)),lost_strong=int(sum(loss&strong)),reachable_any_generated_unlimited=int(sum(~b&strong&op)),
            r174_any=int(sum(b)),r175_any=int(sum(p)),gained_any=int(sum(gain)),lost_any=int(sum(loss)),
            added_slots=total,added_with_any_intact_match=int(sum(near(m,add))),
            added_with_strong_intact_match=int(sum(near(m[strong],add))),displaced_with_any_match=int(sum(near(m,c['extra'][len(c['extra'])-total:]))),
            new_covered_missing_R171=int(sum(p&~c0&strong)),R174_covered_missing_R171=int(sum(b&~c0&strong))))
        donor[r['key']].append((int(sum((p&strong)))-int(sum((b&strong))),nstrong,(int(sum(p))-int(sum(b)))/len(m),
            float(sum((p&strong))/nstrong),float(sum((b&strong))/nstrong)))
        sc[r['key']]=r['scaffold']
        if detailed:
            sw=m[strong]
            for name,roster in [('R174',c['all']),('R175',pr['roster'])]:
                mat=sparse.csr_matrix(abs(sw[:,None]-roster[None,:])<=TOL)
                counts[name+'_one_to_one_strong']+=int((maximum_bipartite_matching(mat,perm_type='column')>=0).sum())
            for i in np.flatnonzero(strong&(~b|loss)):
                source=''
                if len(add) and a[i]:
                    j=np.argmin(abs(add-m[i]));source=('direct_donor_product','shifted_donor_loss','wet_complement')[pr['family'][j]]
                traces.append(dict(key=r['key'],program=r['program'],mz=float(m[i]),height=float(y[i]),R171=bool(c0[i]),
                    R174=bool(b[i]),R175=bool(p[i]),unrestricted_new_source=bool(op[i]),new_source=source,
                    inside_product_range=bool(10<m[i]<r['wet_prec']+H2O-1.51)))
    keys=sorted(donor);metrics=[]
    for key in keys:
        arr=np.array(donor[key]);metrics.append([np.mean(arr[:,0]/arr[:,1]),np.mean(arr[:,2]),np.mean(arr[:,3]),np.mean(arr[:,4])])
    metrics=np.asarray(metrics)
    res=dict(counts={k:int(v) for k,v in counts.items()},molecules=len(keys),macro_strong_delta=float(metrics[:,0].mean()),
        macro_all_delta=float(metrics[:,1].mean()),macro_R175_strong=float(metrics[:,2].mean()),macro_R174_strong=float(metrics[:,3].mean()))
    if detailed:res['macro_strong_delta_scaffold_ci95']=sample_ci(keys,[sc[k] for k in keys],metrics[:,0])
    return res,traces


def save_predictions(name,rows,cells,pred):
    path=HERE/(name+'_predictions.json.gz')
    zipped(path,[dict(key=r['key'],program=r['program'],r174=c['all'].tolist(),r171=c['old'].tolist(),
        added=p['added'].tolist(),family=p['family'].tolist(),roster=p['roster'].tolist(),donors=p['donors'])
        for r,c,p in zip(rows,cells,pred,strict=True)])
    return sha(path)


def run(base):
    global raw_view,peer_index,components,initial_score
    sys.path.insert(0,str(base))
    from study import raw_view,peer_index,components,load_rows,parents,get_lock,partition
    from mechanism import initial_score
    policy,gaps,heads=get_lock();bs=parents();train=load_rows('train')
    fit=[r for r in train if partition(r)];cal=[r for r in train if not partition(r)]
    bank=Bank(fit);print('bank',len(fit),len(set(r['key'] for r in fit)),flush=True)
    # Reuse a single mass-universe for each quota's cells; the full generation suffix is identical.
    settings=[(n,c,q) for n in (8,24) for c in (False,True) for q in (8,16,32,64)]
    cells=prep(fit,bs,gaps,heads,policy);allp=generate(bank,fit,cells,'fit',settings)
    opts=[]
    for setting,pr in allp.items():
        mt,_=evaluate(fit,cells,pr,False);opts.append(dict(setting=setting,**mt))
    best=max(opts,key=lambda o:(o['macro_strong_delta'],o['macro_all_delta'],-o['setting'][2]))
    setting=tuple(best['setting']);del cells,allp,pr
    save(HERE/'fit_lock.json',dict(setting=setting,choices=opts,
        protocol=sha(HERE/'protocol.md'),code=sha(Path(__file__)),
        r174_lock=sha(base/'results/prediction_lock.json'),fit_molecules=len({r['key'] for r in fit}),cal_molecules=len({r['key'] for r in cal})))
    print('fit chosen',setting,best['macro_strong_delta'],flush=True)
    results={};locks={}
    for split in ('calibration','historical','clean_dev'):
        if split=='calibration':rows=cal
        elif split=='historical':rows=load_rows('historical')
        else:rows=[r for r in load_rows('dev') if r['key']!='HVKAFWVJCVJLRM']
        assert {r['scaffold'] for r in fit}.isdisjoint({r['scaffold'] for r in rows})
        cs=prep(rows,bs,gaps,heads,policy)
        predictions={}
        for mode in ('true','mass','shuffled'):
            pred=generate(bank,rows,cs,split,[setting],mode)[setting]
            locks[split+'_'+mode]=save_predictions(split+'_'+mode,rows,cs,pred)
            predictions[mode]=pred
        save(HERE/'prediction_hashes.json',locks)
        results[split]={}
        for mode,pred in predictions.items():
            mt,logs=evaluate(rows,cs,pred)
            results[split][mode]=mt
            if mode=='true':zipped(HERE/(split+'_strong_cases.json.gz'),logs)
        primary=results[split]['true']
        save(HERE/'results.json',results)
        print(split,primary,flush=True)
        if split=='calibration' and primary['macro_strong_delta']<=0:break
    return results


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('r174',type=Path)
    with threadpool_limits(1):run(p.parse_args().r174.resolve())
