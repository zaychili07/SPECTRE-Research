"""Write candidate-aligned feature arrays from masked query spectra and selected slates."""
import argparse
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from rdkit import RDLogger
from common162 import BASE, cases, save, sha
from hydration import HERE, NAMES, WATER, features

PANELS={'AP':BASE/'spectre166/panel','AQ':BASE/'spectre166/external/full_panel','AR':BASE/'spectre167/confirmation/work'}

def run_one(job):
    source,output,rows,core=job
    if output.exists():return
    with np.load(source) as z:s=z['sm'].astype(str)
    start=0
    x=np.empty((len(s),len(NAMES)),'f4')
    if core is not None and core.is_file():
        with np.load(core) as previous:
            first=previous['sm'];n=len(first)
            if not np.array_equal(s[:n],first):raise ValueError('Pool prefix is not identical')
            x[:n]=previous['x'];start=n
    x[start:]=features(rows,s[start:])
    temp=output.with_suffix('.part')
    with temp.open('wb') as f:np.savez_compressed(f,sm=s,x=x,names=np.asarray(NAMES))
    temp.replace(output)

def export(panel,augmented,workers):
    RDLogger.DisableLog('rdApp.*')
    home=HERE.parent/'pools';dest=HERE/'features';core=dest/panel
    if augmented:home=home/'augmented';dest=dest/'augmented'
    if panel in PANELS: mask=PANELS[panel]/'masked.parquet'
    else: raise ValueError('Use features(rows, smiles) directly for custom queries')
    rows=cases(mask);folder=home/panel;out=dest/panel;out.mkdir(parents=True,exist_ok=True)
    ids=sorted(rows);start=time.monotonic()
    inputs=[folder/(c+'.npz') for c in ids]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        remaining=set(ids)
        while remaining:
            ready=sorted(c for c in remaining if (folder/(c+'.npz')).is_file())
            if not ready:
                if time.monotonic()-start>3600: raise TimeoutError('Pending input slates')
                time.sleep(2);continue
            jobs=[(folder/(c+'.npz'),out/(c+'.npz'),rows[c],core/(c+'.npz') if augmented else None) for c in ready]
            for _ in pool.map(run_one,jobs):pass
            remaining.difference_update(ready)
            print(panel,'slates processed',len(ids)-len(remaining),flush=True)
    save(out/'manifest.json',dict(mask_sha256=sha(mask),slates={f.name:sha(f) for f in inputs},
         features={f.name:sha(out/f.name) for f in inputs},columns=NAMES,seconds=round(time.monotonic()-start,2)))

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('panel');a.add_argument('--augmented',action='store_true')
    a.add_argument('--workers',type=int,default=1);v=a.parse_args();export(v.panel,v.augmented,v.workers)
