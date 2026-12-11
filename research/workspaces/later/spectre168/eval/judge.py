"""Commit complete slates and rankings, then score using the competition implementation."""
import argparse
import csv
import gzip
import json
import math
import sys
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from rdkit import RDLogger
from common162 import cases, identity, official_metric, read, save, sha

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1]
C = BASE/'spectre167/confirmation'
A = BASE/'spectre166'
R = BASE/'spectre167'
sys.path.insert(0,str(C))
from uncertainty import summarize
from grade_confirmation import orders as validated_orders
WATER={'[M-H2O+H]+','[M-2H2O+H]+','[M-H2O-H]-'}

def panel(tag):
    if tag=='AP':return A/'panel', R/'adduct/orders/internal/strong.csv', 'Exposed internal development'
    if tag=='AQ':return A/'external/full_panel', R/'adduct/orders/external/strong.csv', 'Exposed prior external development'
    if tag=='AR':return R/'next_holdout/full_panel', C/'predictions/r167.csv', 'Reopened historical external transfer; previously seen limits'
    if tag=='AS':return HERE/'availability/full_panel', HERE/'fresh/predictions/r167.csv', 'Prospective external; July commercial standards, previously training-eligible hash stratum'
    if tag=='AT':return HERE/'availability/original_full_panel', HERE/'supplement/predictions/r167.csv', 'Prospective small supplementary original hash reserve'
    raise ValueError(tag)

def relative(path):
    name=Path(path).absolute().relative_to(BASE)
    if '..' in name.parts:raise ValueError('Use normalized file paths')
    return str(name)

def validate_file(path,h):
    if sha(path)!=h:raise ValueError(f'Commitment changed: {path}')

def verify_orders(path,ids):
    rows=validated_orders(path)
    if set(rows)!=set(ids):raise ValueError(f'Masked/predicted query ID mismatch: {path}')
    for q,v in rows.items():
        keys={identity(s) for s in v}
        if None in keys or len(keys)!=25:raise ValueError(f'Invalid or duplicate organizer identity: {path}:{q}')
    return rows

def commit(path,data,exclusive=False):
    if path.is_file():
        if read(path)!=data:raise ValueError(f'A different commitment already exists: {path}')
        return
    path.parent.mkdir(parents=True,exist_ok=True)
    if exclusive:
        with path.open('x') as f:f.write(json.dumps(data,sort_keys=True,indent=2)+'\n')
    else:save(path,data)

def seal(tag,method,out,inputs,arm_entries,stage_entries,primary):
    p,base,role=panel(tag);spec=read(p/'split.json')
    mask=p/'masked.parquet';validate_file(mask,spec['masked_sha256'])
    ids=sorted(cases(mask))
    arms={n:relative(f) for n,f in arm_entries}
    stages={n:relative(f) for n,f in stage_entries}
    if len(arms)!=len(arm_entries) or len(stages)!=len(stage_entries) or 'r167' in arms or primary not in arms:
        raise ValueError('Arm and stage names must be unique, including the immutable R167 baseline')
    arms={'r167':relative(base),**arms}
    deps=[mask,p/'split.json',HERE/'R167_frozen_limits.json',HERE/'judge.py',Path(official_metric.__file__),*inputs]
    if tag in ('AS','AT'):
        ref=read((HERE/('fresh' if tag=='AS' else 'supplement'))/'baseline_lock.json')
        validate_file(base,ref['files'][relative(base)])
        if spec['answers_sha256']!=ref['private_truth_sha256_from_split']:
            raise ValueError('Source answer commitment differs from baseline')
        deps.extend([HERE/'availability/protocol.json',(HERE/('fresh' if tag=='AS' else 'supplement'))/'baseline_lock.json'])
    files={relative(f):sha(f) for f in deps}
    for f in arms.values():
        verify_orders(BASE/f,ids)
        files[f]=sha(BASE/f)
    for stage in stages.values():
        path=BASE/stage
        if path.is_dir():
            for q in ids:
                f=path/(q+'.npz')
                with np.load(f) as z:
                    if 'sm' not in z or z['sm'].ndim!=1:raise ValueError(f'Invalid slate: {f}')
                files[relative(f)]=sha(f)
        elif path.is_file() and path.suffix in ('.gz','.json'):
            files[stage]=sha(path)
        else:raise ValueError(f'Unsupported stage source: {path}')
    token=dict(panel=tag,case_ids=ids,molecules=len(ids),role=role,method=method,primary=primary,arms=arms,stages=stages,
               truth_sha256_from_split=spec['answers_sha256'],files=files)
    if tag=='AS':
        # A separate central registration prevents declaring a different primary if searching more than one arm.
        reg=read(HERE/'primary_registration.json')
        if reg['method']!=method or primary!=reg['arm']:raise ValueError('Method differs from registered fresh primary')
        for file,digest in reg['policy_sha256'].items():validate_file(BASE/file,digest)
        token['primary_registration_sha256']=sha(HERE/'primary_registration.json')
    commit(out,token,True);print('sealed',tag,len(ids),sha(out),flush=True)

def first(values,target):
    return next((i for i,s in enumerate(values,1) if identity(str(s)) in target),0)

def load_stage(path,ids):
    if path.is_dir():
        result={}
        for q in ids:
            with np.load(path/(q+'.npz')) as z:result[q]=z['sm'].tolist()
        return result
    if path.suffix=='.gz':
        with gzip.open(path,'rt') as fh:return json.load(fh)
    return read(path)

def score_rows(rows,gold,order,baseline):
    stats=summarize(rows)
    ids=[r[0] for r in rows]
    cols=['molecule_id','smiles']
    solution=pd.DataFrame([(c,','.join(gold[c]['smiles'])) for c in ids],columns=cols)
    predictions=pd.DataFrame([(c,';'.join(order[c])) for c in ids],columns=cols)
    official=float(official_metric.score(solution,predictions,cols[0],max_rank=25))
    if not math.isclose(official,stats['primary'],abs_tol=1e-12,rel_tol=0):
        raise ValueError('Organizer and direct molecule score differ')
    n=len(rows)
    stats.update(official_mrr25=official,recall25=stats['primary_top25']/n,
                 conditional_mrr25=official*n/stats['primary_top25'] if stats['primary_top25'] else None,
                 conditional_baseline=stats['baseline']*n/stats['baseline_top25'] if stats['baseline_top25'] else None,
                 old_hits_lost=sum(bool(b) and not a for _,b,a in rows),
                 new_hits=sum(bool(a) and not b for _,b,a in rows),harm_to_firsts=sum(b==1 and a!=1 for _,b,a in rows))
    return stats

def evaluate(lock_path,expected,out):
    validate_file(lock_path,expected);lock=read(lock_path);tag=lock['panel'];ids=lock['case_ids']
    for name,h in lock['files'].items():validate_file(BASE/name,h)
    p,base,role=panel(tag);sp=read(p/'split.json')
    if tag=='AS':
        validate_file(HERE/'primary_registration.json',lock['primary_registration_sha256'])
    truth=p/sp.get('private_answers','answers.json')
    validate_file(truth,lock['truth_sha256_from_split'])
    gold=read(truth)
    if set(gold)!=set(ids):raise ValueError('Wrong truth roster')
    q=cases(p/'masked.parquet')
    targets={c:{identity(s) for s in gold[c]['smiles']} for c in ids}
    for c in ids:
        if None in targets[c] or {v[0] for v in targets[c]}!={gold[c]['key']}:raise ValueError('Gold connectivity disagreement')
    sm={k:load_stage(BASE/v,ids) for k,v in lock['stages'].items()}
    orders={k:verify_orders(BASE/v,ids) for k,v in lock['arms'].items()}
    old={c:first(orders['r167'][c],targets[c]) for c in ids}
    labels={c:('water_loss' if any(r.get('adduct') in WATER for r in q[c]) else 'other') for c in ids}
    ranks={arm:{c:first(d[c],targets[c]) for c in ids} for arm,d in orders.items()}
    at={stage:{c:first(d[c],targets[c]) for c in ids} for stage,d in sm.items()}
    groups={'all':ids,**{g:[c for c in ids if labels[c]==g] for g in sorted(set(labels.values()))}}
    stats={};reach={}
    for g,subset in groups.items():
        stats[g]={a:score_rows([(c,old[c],r[c]) for c in subset],gold,orders[a],old) for a,r in ranks.items()}
        reach[g]={s:dict(n=len(subset),reachable=sum(r[c]>0 for c in subset),ceiling=sum(r[c]>0 for c in subset)/len(subset),
                    previously_missing_reachable=sum(r[c]>0 and old[c]==0 for c in subset)) for s,r in at.items()}
    out.mkdir(exist_ok=True,parents=True)
    with (out/'case_ranks.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['molecule_id','group',*at,*ranks])
        for c in ids:w.writerow([c,labels[c],*[r[c] or '' for r in at.values()],*[r[c] or '' for r in ranks.values()]])
    primary=stats['all'][lock['primary']]
    report=dict(panel=tag,method=lock['method'],primary=lock['primary'],role=role,n=len(ids),scans=sum(map(len,q.values())),statistics=stats,
                stage_retention=reach,prediction_lock_sha256=expected,outcome_sha256=sha(truth),case_ranks_sha256=sha(out/'case_ranks.csv'),
                official_scorer_sha256=sha(Path(official_metric.__file__)),fresh_primary=(tag=='AS'),
                passes_submission_gate=(primary['primary']>=.5) if tag=='AS' else None,kaggle_submitted=False)
    commit(out/'scorecard.json',report);print(tag,lock['primary'],primary,flush=True)
    return report

if __name__=='__main__':
    RDLogger.DisableLog('rdApp.*')
    for fn in ('canonicalize_smiles_to_ik14','heavy_atom_composition'):
        setattr(official_metric,fn,lru_cache(150000)(getattr(official_metric,fn)))
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest='action',required=True)
    s=sub.add_parser('seal');s.add_argument('--panel',choices=['AP','AQ','AR','AS','AT'],required=True)
    s.add_argument('--method',required=True);s.add_argument('--primary',default='r168');s.add_argument('--out',type=Path,required=True)
    s.add_argument('--arm',action='append',nargs=2,required=True);s.add_argument('--stage',nargs=2,action='append',default=[])
    s.add_argument('--input',type=Path,action='append',default=[])
    g=sub.add_parser('grade');g.add_argument('--lock',type=Path,required=True);g.add_argument('--expected',required=True);g.add_argument('--out',type=Path,required=True)
    a=parser.parse_args()
    if a.action=='seal':seal(a.panel,a.method,a.out,a.input,a.arm,a.stage,a.primary)
    else:evaluate(a.lock,a.expected,a.out)
