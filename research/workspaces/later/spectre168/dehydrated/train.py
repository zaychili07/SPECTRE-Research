"""Fit and cross-check query-normalized, same-formula molecular discrimination."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import gzip
import hashlib
import json

import numpy as np
from rdkit import RDLogger
from scipy.optimize import minimize
from scipy.special import expit
from common162 import save, sha
from hydration import features, HERE, NAMES

def calc(r):return features(r['scans'],[r['sm'],*r['alts']])

def fit(mats,columns):
    d=np.concatenate([x[:1,columns]-x[1:,columns] for x in mats])
    w=np.concatenate([np.full(len(x)-1,1/(len(x)-1)/len(mats)) for x in mats])
    scale=np.maximum(.015,np.sqrt(np.sum(w[:,None]*d**2,axis=0)))
    d=d/scale
    def objective(theta):
        z=d@theta
        return w@np.logaddexp(0,-z)+.12*theta@theta,-d.T@(w*expit(-z))+.24*theta
    coef=minimize(objective,np.zeros(len(columns)),method='L-BFGS-B',jac=True).x
    return scale, coef

def metrics(y):
    pair_acc=[(np.sum(q[0]>q[1:])+.5*np.sum(q[0]==q[1:]))/(len(q)-1) for q in y]
    rr=[np.mean(1/np.arange(1+np.sum(q[1:]>q[0]),2+np.sum(q[1:]>=q[0]))) for q in y]
    return dict(n=len(y),macro_pair_accuracy=float(np.mean(pair_acc)),mean_reciprocal_rank_random_ties=float(np.mean(rr)))

def main():
    RDLogger.DisableLog('rdApp.*')
    data=json.load(gzip.open(HERE/'reference.json.gz'))
    with ProcessPoolExecutor(max_workers=2) as pool:mats=list(pool.map(calc,data,chunksize=4))
    folds=np.array([int.from_bytes(hashlib.sha256(('R168-H2O:'+r['formula']).encode()).digest()[:4],'big')%5 for r in data])
    arms={'parent':np.arange(3),'parent_with_propensity':np.arange(5),'transformed_only':np.arange(3,len(NAMES)),'all':np.arange(len(NAMES))}
    report={};weights={}
    for name,col in arms.items():
        out=[None]*len(mats)
        for fold in range(5):
            tr=np.flatnonzero(folds!=fold);te=np.flatnonzero(folds==fold)
            scale,coef=fit([mats[i] for i in tr],col)
            for i in te:out[i]=(mats[i][:,col]/scale)@coef
        scale,coef=fit(mats,col);weights[name]=dict(scale=scale.tolist(),coef=coef.tolist(),columns=col.tolist())
        if name=='all':np.savez_compressed(HERE/'weights.npz',scale=scale,coef=coef)
        report[name]=metrics(out)
    save(HERE/'calibration.json',dict(reference_sha256=sha(HERE/'reference.json.gz'),code_sha256=sha(HERE/'hydration.py'),fit_sha256=sha(__file__),
        protocol_sha256=sha(HERE/'protocol.json'),diagnostic_oof_formula=report,weights=weights,
        positive_has_explicit_product=sum(bool(x[0,3]) for x in mats),all_queries=len(mats)))
    print(report,flush=True)
if __name__=='__main__':main()
