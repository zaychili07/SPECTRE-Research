"""Measure the opportunity within the frozen R174 peak and height budgets."""
import os
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,os.environ.get('SPECTRE_R174',str(ROOT.parent/'SPECTRE_R174')))
import csv
import gzip
import json
import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment
from threadpoolctl import threadpool_limits
from study import components, get_lock, load_rows, parents, partition, output, metrics, summarize, changes
from metrics173 import measured_assignment
from vertices import TOL
from mechanism import initial_score


def write(name,value):
    (ROOT/name).write_text(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+'\n')


def records():
    rows=load_rows('train')
    return {'calibration':[r for r in rows if not partition(r)],'historical':load_rows('historical'),
            'clean':[r for r in load_rows('dev') if r['key']!='HVKAFWVJCVJLRM']}


def oracle(masses,heights,ym,y,parent_score):
    # Weight matching prioritizes larger measured heights then smaller mass error. Retain deterministic parent ties.
    dist=np.abs(ym[:,None]-masses);n=len(ym)
    gain=np.where(dist<=TOL,y[:,None]+1e-5*(1-dist/TOL)/max(n,1),-1.)
    gain=np.column_stack([gain,np.zeros((n,n))])
    rows,cols=linear_sum_assignment(-gain);use=cols<len(masses)
    target=np.zeros(len(masses));target[cols[use]]=y[rows[use]]
    order=np.lexsort((masses,-parent_score,-target))[:len(heights)]
    heights=np.sort(heights)[::-1];si=np.argsort(masses[order])
    return masses[order[si]],heights[si]


def stats(rows,cells,policy,which):
    out=[]; products=[]
    for r,c in zip(rows,cells,strict=True):
        mz,h=output(c,r['wet_prec'],None if which=='R171' else policy)
        if which.startswith('oracle'):
            if which=='oracle_roster':
                mz,h=oracle(c['m'],h,r['dm'],r['dw'],initial_score(c,policy))
            else:
                mz,h=oracle(mz,h,r['dm'],r['dw'],h)
        met=metrics(r,c,mz,h,True)
        _,indexed=measured_assignment(mz,h,r['dm'],r['dw'])
        strong=(r['dw']>=.5)
        met['strong_matched_count']=int(np.count_nonzero(strong&(indexed>=0)))
        met['measured_strong_count']=int(strong.sum())
        out.append(dict(key=r['key'],program=r['program'],**met))
        products.append((mz,h))
    return pd.DataFrame(out),products


def report(frame):
    fields=['measured_strong_count','strong_matched_count','n_new_emitted_strong','n_new_permitted_strong']
    return dict(metrics=summarize(frame),counts={f:int(frame[f].sum()) for f in fields})


def main():
    policy,gaps,heads=get_lock();bs=parents();summary={}
    for split,rows in records().items():
        cs=components(rows,bs,gaps,heads)
        arms={}
        for mode in ('R171','R174','oracle_fixed_emitted','oracle_roster'):
            frame,p=stats(rows,cs,policy,mode)
            arms[mode]=report(frame)
            arms[mode]['point_gates']=changes(arms['R171']['metrics'],arms[mode]['metrics'])
        for k in ('oracle_fixed_emitted','oracle_roster'):
            arms[k]['status']='Target-informed diagnostic with the exact original R174 per-scan height multiset.'
        summary[split]=arms
        print(split,[(a,round(b['metrics']['strong_shortfall'],4),b['counts']['strong_matched_count'],b['counts']['n_new_emitted_strong']) for a,b in arms.items()],flush=True)
    write('oracle.json',summary)
if __name__=='__main__':
    with threadpool_limits(1):main()
