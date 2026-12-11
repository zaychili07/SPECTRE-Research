"""Learn a structural evidence correction from the same molecule measured before and after water loss."""
from functools import lru_cache
import hashlib
import json
import gzip
import numpy as np
from scipy.spatial.distance import cdist
from scipy.linalg import solve
from common162 import BASE, sha, save
from positive_kernel import model, kernel, prepare
from feature import MASS
from hydration import HERE, WATER
import run as rt

BANK=HERE.parent/'wide/bank.npz'
REG=1.0
ADDUCTS=tuple(MASS)

def readouts(rows,pol):
    good=[(i,obs) for i,r in enumerate(rows) if (obs:=prepare(r)) is not None]
    out=np.full((len(rows),1024),np.nan,'f4')
    fit=model(pol);prior=fit['prior'][:1024].clip(.008,.992)
    for off in range(0,len(good),128):
        block=good[off:off+128]
        m=np.zeros((len(block),32),'f4');w=np.zeros_like(m);p=[]
        for j,(_, (mz,wt,pr)) in enumerate(block):
            m[j,:len(mz)]=mz;w[j,:len(wt)]=wt;p.append(pr)
        features=kernel.spec_features(kernel.encode(m,w,np.array(p),np.arange(len(p)),len(p)),fit)
        v=(fit['prior'][:1024] + features@fit['coef'][:,:1024]).clip(.008,.992)
        out[[i for i,_ in block]]=np.log(v/(1-v))-np.log(prior/(1-prior))
    return out

def positives(bank):
    group,ad,en,mz,wt,p=(bank[k] for k in ('group','ad','energy','mz','wt','prec'))
    wi=ad==ADDUCTS.index('[M-H2O+H]+');ii=ad==ADDUCTS.index('[M+H]+')
    groups=np.intersect1d(group[wi],group[ii]);idx=np.flatnonzero((wi|ii)&np.isin(group,groups))
    rows=[dict(precursor_mz=p[i],ms2_mzs=mz[i],ms2_normalized_intensities=wt[i]) for i in idx]
    obs=readouts(rows,1); finite=np.isfinite(obs).all(1)
    items=[]
    for g in groups:
        w=np.flatnonzero((group[idx]==g)&wi[idx]&finite);n=np.flatnonzero((group[idx]==g)&ii[idx]&finite)
        if not len(w) or not len(n):continue
        matches=[]
        for j in w:
            d=np.abs(en[idx[j]]-en[idx[n]])
            matches.append(obs[n[d==d.min()]].mean(0))
        items.append((g,obs[w].mean(0),np.mean(matches,axis=0)))
    return np.asarray([k for k,_,_ in items]),np.stack([v for _,v,_ in items]),np.stack([v for _,_,v in items])

def fit(w,delta):
    metric=cdist(w,w,'sqeuclidean')
    sigma=max(float(np.median(metric[np.triu_indices(len(w),1)])),1e-6)
    k=np.exp(-metric/sigma);bias=delta.mean(0)
    coef=solve(k+REG*np.eye(len(k)),delta-bias,assume_a='pos')
    return dict(land=w,bias=bias,coef=coef.astype('f4'),sigma=np.float64(sigma))

def project(w,m):
    return m['bias']+np.exp(-cdist(np.atleast_2d(w),m['land'],'sqeuclidean')/m['sigma'])@m['coef']

@lru_cache(1)
def fitted():
    with np.load(HERE/'paired_model.npz') as f:return dict(f)

def direction(rows):
    """Return the conditional intact-domain shift for measured positive single-water scans only."""
    water=[r for r in rows if r.get('adduct')=='[M-H2O+H]+']
    if not water:return np.zeros(1024,'f4')
    # Bank spectra were physically filtered before top-40 retention. Apply identical masking here.
    slim=[]
    for r in water:
        p=r['precursor_mz'];mz=np.asarray(r['ms2_mzs']);wt=np.asarray(r['ms2_normalized_intensities'])
        ok=np.isfinite(mz)&np.isfinite(wt)&(wt>0)&(mz>10)&(mz<p-1.51)
        inds=np.flatnonzero(ok);inds=inds[np.argsort(-wt[inds],kind='stable')[:40]]
        slim.append(dict(precursor_mz=p,ms2_mzs=mz[inds],ms2_normalized_intensities=wt[inds]))
    obs=readouts(slim,1);obs=obs[np.isfinite(obs).all(1)]
    if not len(obs):return np.zeros(1024,'f4')
    return project(obs.mean(0),fitted())[0]

def train():
    import pyarrow.parquet as pq
    forms={r['key']:r['form'] for r in pq.read_table(BASE/'spectre163/work/measured.parquet',columns=['key','form']).to_pylist()}
    with np.load(BANK) as b:
        groups,w,ii=positives(b);keys=b['keys'][groups];fp=b['fp'][groups]
    folds=np.array([int(hashlib.sha256(forms[k].encode()).hexdigest()[:10],16)%5 for k in keys])
    delt=ii-w
    cond=np.empty_like(w);constant=np.empty_like(w)
    for n in range(5):
        tube=folds==n; m=fit(w[~tube],delt[~tube]);cond[tube]=project(w[tube],m);constant[tube]=m['bias']
    with gzip.open(HERE/'reference.json.gz','rt') as f:ref={r['key']:r for r in json.load(f)}
    dev={}
    for name,arr in [('water',w),('mean_shift',w+constant),('learned',w+cond),('observed_intact',ii)]:
        ranks=[]
        for k,v in zip(keys,arr):
            if k not in ref:continue
            r=ref[k];bits=np.asarray([rt.structure(s)[0][:128] for s in [r['sm'],*r['alts']]])
            s=rt.bit_score(bits,v);ranks.append(1+int(np.count_nonzero(s[1:]>=s[0])))
        dev[name]=dict(loss=float(np.mean((ii-arr)**2)),rank_queries=len(ranks),mrr=float(np.mean(1/np.asarray(ranks))))
    np.savez_compressed(HERE/'paired_model.npz',**fit(w,delt))
    save(HERE/'paired_calibration.json',dict(matched_positive_molecules=len(w),source=sha(BANK),
        regularizer=REG,evaluation='Five formula-grouped folds of paired source structures; historical prior learned by a separate model.',metrics=dev))
    print(len(w),dev,flush=True)
if __name__=='__main__':train()
