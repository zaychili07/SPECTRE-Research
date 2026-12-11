"""Run the unchanged physical graph and admissions on cohorts sized by their sealed masked queries."""
import argparse
from concurrent.futures import ProcessPoolExecutor
import time
import numpy as np
from rdkit import RDLogger
from common162 import cases, read, save, sha, write_orders
from export import run_one
from hydration import HERE,NAMES
from ranking import orders

def run(panel,workers):
    if panel not in ('AS','AT'):raise ValueError('Expected fresh cohort AS or AT')
    work=HERE.parent/'eval'/('fresh' if panel=='AS' else 'supplement')/'work'
    mask=work/'masked.parquet';split=read(work/'split.json')
    if sha(mask)!=split['masked_sha256']:raise ValueError('Masked panel hash differs from split')
    rows=cases(mask);expected=set(rows)
    if not expected or any(not c.startswith(panel) for c in expected):raise ValueError('Unexpected masked query IDs')
    inputs=HERE.parent/'pools/augmented'/panel;feat=HERE/'features/augmented'/panel;out=HERE/'orders/augmented'/panel
    for d in [feat,out]:d.mkdir(exist_ok=True,parents=True)
    remaining=expected.copy();start=time.monotonic()
    with ProcessPoolExecutor(max_workers=workers) as pool:
        while remaining:
            ready=sorted(c for c in remaining if (inputs/(c+'.npz')).is_file())
            if not ready:
                if time.monotonic()-start>21600:raise TimeoutError('Requested masked candidate slates are incomplete')
                time.sleep(3);continue
            jobs=[(inputs/(c+'.npz'),feat/(c+'.npz'),rows[c],None) for c in ready]
            for _ in pool.map(run_one,jobs):pass
            remaining.difference_update(ready);print(panel,len(expected)-len(remaining),len(expected),flush=True)
    predictions={};seen={};hashes={}
    for c in sorted(expected):
        p=inputs/(c+'.npz');f=feat/p.name
        with np.load(p) as z,np.load(f) as h:
            if not np.array_equal(z['sm'],h['sm']):raise ValueError('Molecule alignment failed')
            if not np.array_equal(h['names'],NAMES):raise ValueError('Incompatible graph feature columns')
            predictions[c]=z['sm'][orders(h['x'],z)['admit_full']].tolist()
        hashes[p.name]=sha(f);seen[p.name]=[sha(p),hashes[p.name]]
    if len(predictions)!=len(expected):raise ValueError('Incomplete predictions')
    path=out/'admit_full.csv';write_orders(path,predictions)
    save(feat/'manifest.json',dict(mask_sha256=sha(mask),slates={k:v[0] for k,v in seen.items()},
            features=hashes,columns=NAMES,seconds=round(time.monotonic()-start,2)))
    save(out/'lock.json',dict(panel=panel,augmented=True,n=len(predictions),blind_files=seen,
            weights=sha(HERE/'weights.npz'),code=sha(HERE/'ranking.py'),adapter=sha(__file__),
            calibration=sha(HERE/'calibration.json'),rankings={'admit_full':sha(path)}))
    print(panel,'sealed',len(predictions),flush=True)
if __name__=='__main__':
    RDLogger.DisableLog('rdApp.*');p=argparse.ArgumentParser();p.add_argument('panel');p.add_argument('--workers',type=int,default=1)
    args=p.parse_args();run(args.panel,args.workers)
