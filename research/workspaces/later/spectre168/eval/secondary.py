"""Independently lock and grade the separately registered five-route model."""
import argparse
import csv
import json
from pathlib import Path
from functools import lru_cache

import numpy as np
from rdkit import RDLogger

from judge import HERE,BASE,WATER,cases,identity,read,sha,panel,verify_orders,first,score_rows,official_metric,relative,commit,validate_file

BROAD=HERE.parent/'pools/broad'
REG=HERE/'secondary_registration.json'
def seal(tag):
    registered=read(REG)
    validate_file(BROAD/'secondary_prelock.json',registered['independent_development_freeze_sha256'])
    validate_file(BROAD/'policy.json',registered['policy_sha256'])
    data,baseline,_=panel(tag)
    mask=data/'masked.parquet';split=data/'split.json'
    ids=sorted(cases(mask));spec=read(split)
    validate_file(mask,spec['masked_sha256'])
    chosen=BROAD/tag/'orders/selected.csv';reference=BROAD/tag/'orders/commitment.json'
    src_files=[Path(__file__),REG,BROAD/'secondary_prelock.json',BROAD/'policy.json',mask,split,baseline,chosen,reference,
               Path(official_metric.__file__),HERE/'judge.py',*[BROAD/tag/(c+'.npz') for c in ids]]
    verify_orders(baseline,ids);verify_orders(chosen,ids)
    if tag in ('AS','AT'):
        prev=HERE/('fresh' if tag=='AS' else 'supplement')/'baseline_lock.json';src_files.append(prev)
        validate_file(baseline,read(prev)['files'][relative(baseline)])
    obj=dict(panel=tag,method=registered['method'],role='secondary nonqualifying',submission_gate_applies=False,
           ids=ids,primary_registration_sha256=sha(HERE/'primary_registration.json'),truth_sha256_from_split=spec['answers_sha256'],
           selected=relative(chosen),baseline=relative(baseline),files={relative(p):sha(p) for p in src_files})
    dest=HERE/'secondary'/tag/'lock.json'
    commit(dest,obj,True);return dest

def grade(tag,expected):
    out=HERE/'secondary'/tag;lock=out/'lock.json';validate_file(lock,expected)
    obj=read(lock)
    for path,h in obj['files'].items():validate_file(BASE/path,h)
    data,_,_=panel(tag);spec=read(data/'split.json')
    truth=data/spec['private_answers']
    validate_file(truth,obj['truth_sha256_from_split'])
    gold=read(truth);ids=obj['ids']
    if set(gold)!=set(ids):raise ValueError('Mismatched scored roster')
    q=cases(data/'masked.parquet')
    old=verify_orders(BASE/obj['baseline'],ids);new=verify_orders(BASE/obj['selected'],ids)
    head={};tail={};ranks={};sizes={}
    for c in ids:
        target={identity(s) for s in gold[c]['smiles']};raw_keys={k[0] for k in target}
        with np.load(BROAD/tag/(c+'.npz')) as z:
            locs=np.flatnonzero(np.isin(z['key'],list(raw_keys)))
            positions=[i for i in locs if identity(str(z['sm'][i])) in target]
            sizes[c]=len(z['key']);aug=z['augmented']
            head[c]=any(bool(aug[i]) for i in positions)
            tail[c]=bool(positions)
        ranks[c]=(c,first(old[c],target),first(new[c],target))
        if ranks[c][2] and not tail[c]:raise ValueError('Positive top-25 absent from broad slate')
    labels={c:('water_loss' if any(r.get('adduct') in WATER for r in q[c]) else 'other') for c in ids}
    groups={'all':ids,**{g:[c for c in ids if labels[c]==g] for g in sorted(set(labels.values()))}}
    metrics={}
    for group,subset in groups.items():
        stats=score_rows([ranks[c] for c in subset],gold,new,old)
        ba=sum(tail[c] for c in subset);sm=sum(head[c] for c in subset)
        stats.update(broad_reachable=ba,augmented_reachable=sm,reachable_only_at_broad_depth=ba-sm,broad_ceiling=ba/len(subset),
                     broad_to_top25_losses=ba-stats['primary_top25'],min_candidates=min(sizes[c] for c in subset),max_candidates=max(sizes[c] for c in subset))
        metrics[group]=stats
    with (out/'case_ranks.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['molecule_id','group','r167','secondary','in_280','in_broad','broad_candidate_count'])
        for c in ids:w.writerow([c,labels[c],ranks[c][1] or '',ranks[c][2] or '',int(head[c]),int(tail[c]),sizes[c]])
    doc=dict(panel=tag,method=obj['method'],scientific_comparison_only=True,eligible_for_submission=False,statistics=metrics,
             total_cases=len(ids),scorecard_parent_lock_sha256=expected,truth_sha256=sha(truth),case_ranks_sha256=sha(out/'case_ranks.csv'))
    commit(out/'scorecard.json',doc);print(tag,metrics['all'],flush=True)

if __name__=='__main__':
    RDLogger.DisableLog('rdApp.*')
    for fn in ('canonicalize_smiles_to_ik14','heavy_atom_composition'):
        setattr(official_metric,fn,lru_cache(40000)(getattr(official_metric,fn)))
    p=argparse.ArgumentParser();p.add_argument('action',choices=('seal','grade'));p.add_argument('tag',choices=('AR','AS','AT'));p.add_argument('--expected');a=p.parse_args()
    if a.action=='seal':print(a.tag,sha(seal(a.tag)),flush=True)
    else:grade(a.tag,a.expected)
