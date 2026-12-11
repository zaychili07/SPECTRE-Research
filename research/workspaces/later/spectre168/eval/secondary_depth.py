"""Measure where each reachable answer finishes inside the entire frozen five-route ranking."""
import argparse
import csv
import sys
from pathlib import Path
from statistics import median

import numpy as np
from common162 import cases,identity,read,sha
from judge import BASE,HERE,WATER,commit,panel,validate_file
sys.path.insert(0,str(HERE.parent/'pools/broad'))
from rank import arrays


def audit(tag):
    R=HERE/'secondary'/tag;d=read(R/'scorecard.json');lock=read(R/'lock.json');validate_file(R/'lock.json',d['scorecard_parent_lock_sha256']);root,_,_=panel(tag)
    source=root/read(root/'split.json')['private_answers'];validate_file(source,d['truth_sha256']);gold=read(source);raw=cases(root/'masked.parquet')
    with (R/'case_ranks.csv').open() as f:pub={r['molecule_id']:r for r in csv.DictReader(f)}
    policy=BASE/'spectre168/pools/broad/policy.json';validate_file(policy,read(HERE/'secondary_registration.json')['policy_sha256']);coef=np.array(read(policy)['coefficients']['physical_and_sources']['coef'])
    results={}
    for c in sorted(gold):
        g=gold[c];target={identity(sm) for sm in g['smiles']};p=BASE/'spectre168/pools/broad'/tag/(c+'.npz');validate_file(p,lock['files'][str(p.relative_to(BASE))]);water=any(r['adduct'] in WATER for r in raw[c])
        with np.load(p,allow_pickle=False) as z:
            m,x=arrays(z,water);scores=m+x@coef;order=np.argsort(-scores,kind='stable');matches={i for i in np.flatnonzero(z['key']==g['key']) if identity(str(z['sm'][i])) in target};n=next((j for j,i in enumerate(order,1) if i in matches),0);aug=any(z['augmented'][i] for i in matches)
        assert (n if n<=25 else 0)==int(pub[c]['secondary'] or 0) and bool(n)==bool(int(pub[c]['in_broad'])) and bool(aug)==bool(int(pub[c]['in_280']))
        results[c]=(n,water,aug)
    groups={}
    for name,pred in [('all',lambda n,w,a:True),('water_loss',lambda n,w,a:w),('other',lambda n,w,a:not w),('newly_reached_outside_augmented',lambda n,w,a:n>0 and not a)]:
        selected=[n for n,w,a in results.values() if pred(n,w,a)]
        outside=[v for v in selected if v>25];groups[name]=dict(queries=len(selected),reached=sum(v>0 for v in selected),at={str(k):sum(0<v<=k for v in selected) for k in (1,25,50,100,250,500,1000)},
            median_rank_when_reached_but_outside_top25=median(outside) if outside else None)
    payload=dict(panel=tag,method=d['method'],fixed_scorecard_sha256=sha(R/'scorecard.json'),depth_of_all_eligible_candidates=True,groups=groups)
    out=R/'depth_attribution.json';commit(out,payload,True);print(tag,groups,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('tag',choices=['AR','AS','AT']);a=p.parse_args();audit(a.tag)
