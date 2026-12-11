"""Score rival molecular structures on variable-length upstream candidate lists."""
from __future__ import annotations
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
import hashlib
import json

import numpy as np
from scipy.optimize import minimize
from scipy.special import logsumexp, softmax
from scipy.stats import rankdata
from rdkit import Chem
from rdkit.Chem import rdMolDescriptors

from chemical import design as physical_design
from common162 import cases, read, sha

ROOT = Path(__file__).resolve().parent
STUDY = ROOT.parent
BASE = STUDY.parent
MASKS = {'AP':BASE/'spectre166/panel/masked.parquet', 'AQ':BASE/'spectre166/external/full_panel/masked.parquet',
         'AR':BASE/'spectre167/next_holdout/full_panel/masked.parquet',
         'AS':STUDY/'eval/availability/full_panel/masked.parquet'}
WATER = {'[M-H2O+H]+','[M-2H2O+H]+','[M-H2O-H]-'}


@dataclass
class Query:
    name: str
    sm: np.ndarray
    key: np.ndarray
    water: bool
    prior: np.ndarray
    signals: np.ndarray
    fitted: np.ndarray
    truth: str = ''


def unit(x):
    arr=np.asarray(x,dtype=float)
    return 2*(rankdata(arr,method='average',axis=0)-.5)/len(arr)-1


def probability(ranks):
    ranks=np.asarray(ranks,dtype=float)
    weights=np.zeros(len(ranks))
    keep=ranks>0
    weights[keep]=ranks[keep]**-1.35
    return weights/max(weights.sum(),1.e-30)


@lru_cache(100000)
def formula(sm):
    return rdMolDescriptors.CalcMolFormula(Chem.MolFromSmiles(str(sm)),separateIsotopes=True)


def make_query(name,water,pool,c,h,w,ref_w,hyd_w,hyd_scale):
    sm=pool['sm'].astype(str)
    if not all(np.array_equal(sm, item['sm']) for item in [c,h,w]):
        raise ValueError('Candidate order differs across evidence layers for '+name)
    n=len(sm)
    if not np.array_equal(pool['head_rank'][:25],np.arange(1,26)) or np.any(pool['head_rank'][25:]):
        raise ValueError('Unexpected incumbent position')
    ranks=[pool['head_rank'],pool['native_rank'],pool['forward_rank'],pool['blend_rank'],
           pool['measured_rank'],pool['measured_only_rank']]
    raw_mass=np.column_stack([probability(r) for r in ranks])
    # Measured and global evidence can be inspected for every structure, even when it was not
    # one of the saved thousand catalog CIDs. Missing route membership carries no probability.
    broad=w['features'].astype(float)
    graph=c['x'].astype(float)
    hydration=h['x'].astype(float)
    phys=physical_design(graph,hydration,water)@ref_w
    forms=np.asarray([formula(s) for s in sm])
    local=np.zeros(n)
    for form in np.unique(forms):
        sel=forms==form
        if sel.sum()>1:
            local[sel]=physical_design(graph[sel],hydration[sel],water)@ref_w
    bonded=(hydration/hyd_scale)@hyd_w
    # Independent physical, measured, and generic learned signals, at their declared orientation.
    signals=np.column_stack([phys,local,c['score'],bonded,broad[:,0],broad[:,1],broad[:,2],-broad[:,-1]])
    z=unit(signals)
    # A one-off high peak in a single channel can draw a large slate's maximum by chance.
    # Take the median across three channels as an extra learned feature, keeping disagreements visible.
    consensus=np.median(z[:,[0,4,6]],axis=1)
    x=np.column_stack([z,consensus,z[:,0]*z[:,5],np.max(z[:,[0,4,6]],axis=1)-np.min(z[:,[0,4,6]],axis=1),
                       z[:,[0,3,5]]*int(water),raw_mass[:,0]>0])
    return Query(name,sm,pool['key'].astype(str),bool(water),raw_mass,signals,x)


def feature_paths(tag,name):
    return [STUDY/'pools/augmented'/tag/(name+'.npz'),STUDY/'contrast/augmented'/tag/(name+'.npz'),
            STUDY/'dehydrated/features/augmented'/tag/(name+'.npz'),STUDY/'wide/slates'/tag/(name+'.npz')]


def load_queries(tag,mask=None,with_truth=False):
    if with_truth and tag not in {'AP','AQ'}:
        raise ValueError('Only development truths belong in the fitting process')
    queries=cases(mask or MASKS[tag])
    answers=read(MASKS[tag].parent/'answers.json') if with_truth else {}
    with np.load(STUDY/'calibration/model.npz') as model:
        ref_w=model['all_examples']
    with np.load(STUDY/'dehydrated/weights.npz') as model:
        hyd_w,hyd_scale=model['coef'],model['scale']
    out={}
    for name,rows in sorted(queries.items()):
        group=any(r['adduct'] in WATER for r in rows)
        tables=[]
        for p in feature_paths(tag,name):
            with np.load(p,allow_pickle=False) as npz:tables.append(dict(npz))
        q=make_query(name,group,*tables,ref_w,hyd_w,hyd_scale)
        if with_truth:q.truth=answers[name]['key']
        out[name]=q
    return out


def log_prior(q,head_share):
    route=np.asarray([0.,.22,.21,.18,.18,.21])
    available=q.prior.sum(0)>0
    route*=available
    route=route/route.sum()*(1-head_share) if route.sum() else route
    route[0]=1-route.sum()
    return np.log(np.maximum(q.prior@route,1.e-12))


def target_index(q):
    # Pool keys are normalized organizer keys. The exact official heavy-composition scorer is
    # independently applied to final predictions; the training slates check a unique key match.
    ix=np.flatnonzero(q.key==q.truth)
    if len(ix)>1:
        raise ValueError('Duplicate normalized target '+q.name)
    return int(ix[0]) if len(ix) else None


def fit(data,held_keys=()):
    usable=[]
    denied=set(held_keys)
    for q in data:
        ix=target_index(q)
        if ix is None or q.truth in denied:
            continue
        keep=~np.isin(q.key,list(denied)) if denied else np.ones(len(q.sm),bool)
        x=q.fitted[keep]
        pos=int(keep[:ix].sum())
        # The matrix and within-query ranks are computed from the masked slate before labels.
        prior=log_prior(q,.88)[keep]
        usable.append((x,prior,pos))
    if not usable:raise ValueError('No supervised choices')
    def objective(w):
        reg=.24
        loss=.5*reg*w@w;grad=reg*w.copy()
        for x,b,target in usable:
            s=b+x@w
            loss+=(logsumexp(s)-s[target])/len(usable)
            grad+=(softmax(s)@x-x[target])/len(usable)
        return float(loss),grad
    r=minimize(objective,np.zeros(usable[0][0].shape[1]),method='L-BFGS-B',jac=True)
    if not r.success:raise ArithmeticError(r.message)
    return r.x


def full_scores(q,w,model):
    if model=='parent':return -np.arange(len(q.sm),dtype=float)
    name,prior,amount,guard=model.split('/')
    score=log_prior(q,float(prior))
    if name=='reference':
        # Reference-classified graph log likelihood is anchored to observed alternatives.
        score=score+float(amount)*q.signals[:,0]
    elif name=='physical':
        score=score+float(amount)*(.55*q.signals[:,0]+.25*q.signals[:,1]+.20*q.fitted[:,5])
    elif name=='learned':
        score=score+float(amount)*(q.fitted@w)
    elif name!='prior':
        raise ValueError(name)
    return score


def order(q,w,model):
    score=full_scores(q,w,model)
    ix=np.lexsort((np.arange(len(score)),-score))
    if model!='parent' and model.endswith('/guard') and score[ix[0]]-score[0]<np.log(2):
        ix=np.r_[0,ix[ix!=0]]
    return ix[:25]


MODELS=['prior/.9/0/open',
        'reference/.88/.55/open','reference/.88/1/open','physical/.92/.7/guard',
        'learned/.88/.55/open','learned/.88/1/open','learned/.88/1/guard',
        'learned/.96/.7/guard','learned/.65/1/open']
