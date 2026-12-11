"""Commit the actual union of the 280-candidate scoring slate and measured-admission candidates."""
import argparse
import csv
import gzip
import json
from pathlib import Path

import numpy as np
from common162 import cases,identity,read_orders,save,sha
from judge import panel,relative

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent

def build(tag):
    data,_,_=panel(tag)
    mask=data/'masked.parquet'
    pool=ROOT/'pools/augmented'/tag
    measured=ROOT/'wide'/tag/'admission.csv'
    head=read_orders(measured)
    require=set(cases(mask))
    if set(head)!=require:raise ValueError('Incomplete measured candidate roster')
    inputs={relative(p):sha(p) for p in (mask,measured,Path(__file__))}
    result={};counts={}
    for case in sorted(require):
        p=pool/(case+'.npz')
        inputs[relative(p)]=sha(p)
        with np.load(p) as d:
            values=d['sm'].tolist();keys=d['key'].tolist()
        # The source pool is deduplicated by the same organizer key, and heavy-atom
        # composition is unchanged by tautomer/stereo equivalence.
        present=set(keys)
        for s in head[case]:
            marker=identity(s)[0]
            if marker not in present:
                values.append(s);present.add(marker)
        result[case]=values
        counts[case]=[len(keys),len(values)]
    out=HERE/'union'/tag
    out.mkdir(exist_ok=True,parents=True)
    output=out/'candidates.json.gz'
    raw=gzip.compress((json.dumps(result,sort_keys=True,separators=(',',':'))+'\n').encode(),mtime=0)
    if output.is_file() and output.read_bytes()!=raw:raise ValueError('Refusing to change committed union')
    output.write_bytes(raw)
    save(out/'lock.json',dict(panel=tag,inputs=inputs,candidates_sha256=sha(output),counts=counts,
         definition='Stable, first-occurrence union of the augmented pool (up to 280) and measured-admission top 25 for every molecule. Used only as a reachability ceiling.'))
    print(tag,len(result),sum(c[1]-c[0] for c in counts.values()),sha(output))

if __name__=='__main__':
    from rdkit import RDLogger
    RDLogger.DisableLog('rdApp.*')
    p=argparse.ArgumentParser();p.add_argument('panel');build(p.parse_args().panel)
