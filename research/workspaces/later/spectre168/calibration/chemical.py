"""Conditional structural evidence calibrated on experimentally observed formula-matched rivals."""
import argparse
import gzip
import json
from pathlib import Path
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from rdkit import RDLogger
from scipy.optimize import minimize
from scipy.special import logsumexp, softmax
from scipy.stats import rankdata

from make_cases import ROOT, token
from common162 import save, sha

# These columns use candidate graphs and observations only. Exclude previously fitted spectral predictors.
PHYSICAL_WATER = [3,4,5,7,8]


def ranks(x):
    x = np.asarray(x, dtype=float)
    r = rankdata(x, method='average', axis=0)
    return 2 * (r - .5) / len(x) - 1


def design(contrast, hydration, water):
    c = ranks(contrast)
    h = ranks(hydration[:, PHYSICAL_WATER])
    return np.column_stack((c, c * water, h))


def example(q):
    from contrast168 import score_slate
    from hydration import features
    c, raw = score_slate(q['rows'],q['sm'])
    h = features(q['rows'],q['sm'])
    return design(c,h,q['kind']=='water'), q['target'], raw


def fit(data):
    def loss(w):
        penalty = .12
        objective = .5*penalty*(w@w)
        grad = penalty*w.copy()
        for x, position, _ in data:
            score = x@w
            objective += (logsumexp(score)-score[position])/len(data)
            grad += (softmax(score)@x - x[position])/len(data)
        return objective, grad
    estimate = minimize(loss, np.zeros(data[0][0].shape[1]), method='L-BFGS-B',jac=True)
    if not estimate.success:
        raise ArithmeticError(estimate.message)
    return estimate.x


def metrics(examples, weights):
    results=[]
    for x,t,raw in examples:
        for_score = []
        for sc in (raw, x@weights):
            # Average reciprocal rank over equivalent tie permutations.
            st = np.round(sc,8)
            hi = 1 + int(np.sum(st>st[t]))
            lo = int(np.sum(st>=st[t]))
            for_score.append((np.mean(1./np.arange(hi,lo+1)), int(hi==1)/(lo-hi+1)))
        results.append(for_score)
    means=np.asarray(results).mean(0)
    return dict(n=len(examples),raw_mrr=float(means[0,0]),calibrated_mrr=float(means[1,0]),
                raw_first_rate=float(means[0,1]),calibrated_first_rate=float(means[1,1]))


def train():
    RDLogger.DisableLog('rdApp.*')
    with gzip.open(ROOT/'comparisons.json.gz','rt') as f:
        queries=json.load(f)
    with ProcessPoolExecutor(max_workers=2,mp_context=mp.get_context('fork')) as ex:
        data=list(ex.map(example,queries,chunksize=5))
    held=np.array([int(token('fold|'+q['formula'])[:8],16)%5==0 for q in queries])
    dev=[v for i,v in enumerate(data) if not held[i]]
    w=fit(dev)
    groups={}
    for kind in ['all','water','intact']:
        test=[v for i,v in enumerate(data) if held[i] and (kind=='all' or queries[i]['kind']==kind)]
        groups[kind]=metrics(test,w)
    training_ids={k for i,q in enumerate(queries) if not held[i] for k in q['keys']}
    held_ids={k for i,q in enumerate(queries) if held[i] for k in q['keys']}
    if training_ids & held_ids:
        raise ValueError('Molecular identity crossed trial folds')
    full=fit(data)
    np.savez_compressed(ROOT/'model.npz',development=w,all_examples=full)
    save(ROOT/'training.json',dict(queries=len(data),development=len(dev),holdout=groups,overlap=0,
                                   training_formulas_file=sha(ROOT/'comparisons.json.gz'),
                                   weights_sha256=sha(ROOT/'model.npz'),code_sha256=sha(Path(__file__))))
    print(groups,flush=True)


if __name__=='__main__':
    train()
