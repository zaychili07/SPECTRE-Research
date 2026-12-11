"""Measure candidate survival on the two already reopened development panels."""
import argparse
import csv

import numpy as np
from common162 import cases,identity,read,save,sha
from build import HERE, SPECS


WATER = {'[M-H2O+H]+','[M-2H2O+H]+','[M-H2O-H]-'}


def report(tag, folder):
    if tag not in ('AP','AQ'):
        raise ValueError('Development-only diagnostic')
    work = SPECS[tag][0]
    src=HERE/folder/tag
    manifest=read(src/'manifest.json')
    truth=read(work/'answers.json')
    scans=cases(work/'masked.parquet')
    rows=[]
    for c,g in sorted(truth.items()):
        p=src/(c+'.npz')
        if sha(p)!=manifest['files'][p.name]:raise ValueError('Candidate commitment mismatch')
        good={identity(s) for s in g['smiles']}
        with np.load(p) as z:
            ix=next((i for i,k in enumerate(z['key']) if k==g['key'] and identity(str(z['sm'][i])) in good),None)
            rows.append(dict(case=c,water=any(r['adduct'] in WATER for r in scans[c]),
                             index=ix+1 if ix is not None else 0,
                             admission=str(z['source'][ix]) if ix is not None else 'missing',
                             native=int(z['native_rank'][ix]) if ix is not None else 0))
    result={}
    for name,selected in [('all',rows),('water',[v for v in rows if v['water']]),('other',[v for v in rows if not v['water']])]:
        result[name]={'queries':len(selected),'retained':sum(bool(v['index']) for v in selected),
                     'already_top25':sum(0<v['index']<=25 for v in selected),
                     'native_add':sum(v['admission']=='native' for v in selected),
                     'broad_add':sum(v['admission'] not in ('missing','native','head') for v in selected)}
    stage='augmented' if folder else 'core'
    key=f'development_{stage}_{tag}';save(HERE/(key+'.json'),dict(data_status='development_only',pool_sha256=sha(src/'manifest.json'),groups=result))
    with (HERE/(key+'.csv')).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print(tag,stage,result,flush=True)


if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('tag',choices=['AP','AQ']);a.add_argument('--augmented',action='store_true');o=a.parse_args()
    report(o.tag,'augmented' if o.augmented else '')
