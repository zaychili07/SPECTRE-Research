"""Attribute additional molecule coverage on reopened development sets only."""
from pathlib import Path
import json
import numpy as np
from common162 import identity, read, save, sha
from build import SPECS
from features import HERE
from rank import WATER, load_panel


def run(tag):
    if tag not in ('AP','AQ'):raise ValueError('AP/AQ development only')
    work=SPECS[tag][0];records=load_panel(tag,work,True)
    baseline=read(HERE/'policy.json')['development_metrics'][tag]['physics/incumbent']
    out={}
    for group in ('all','water_loss','other'):
        values = [r for r in records.values() if group=='all' or r['water']==(group=='water_loss')]
        if not values:
            out[group]=dict(n=0)
            continue
        def contains(rec,scope):
            selected=rec['target']
            if scope=='incumbent':selected=selected[:25]
            if scope=='augmented':selected=selected[rec['aug']]
            return int(selected.any())
        out[group]=dict(n=len(values),minimum_pool=min(len(r['sm']) for r in values),median_pool=float(np.median([len(r['sm']) for r in values])),
                maximum_pool=max(map(lambda r:len(r['sm']),values)),
                **{k:sum(contains(r,k) for r in values) for k in ('incumbent','augmented','full_union')})
    out['official_baseline_top25']=baseline['top25']
    assert baseline['top25']==out['all']['incumbent']
    save(HERE/tag/'development_coverage.json',out)
    print(tag,out,flush=True)


if __name__=='__main__':
    for tag in ('AP','AQ'):run(tag)
