"""Recover verified feature rows after an interrupted extraction, reusing the frozen kernel."""
import argparse
from pathlib import Path
import numpy as np
from common162 import identity,read,save,sha
import extract


def cached_or_compute(job):
    name, rows, core, orders, output=job
    loc=output/(name+'.npz')
    if not loc.is_file() or name not in PREFIX:
        return extract.one(job)
    if sha(loc)!=PREFIX[name]:
        raise ValueError('Existing row content changed')
    with np.load(core) as z:initial=z['sm']
    with np.load(loc) as z:
        smiles=z['sm'];n=len(smiles)
        if not np.array_equal(smiles[:len(initial)],initial) or z['x'].shape!=(n,len(extract.COLUMNS)) or not np.all(np.isfinite(z['x'])) or z['rank'].shape!=(n,len(extract.LANES)):
            raise ValueError('Incomplete feature row')
    represented=set(smiles)
    all_cids=set(int(cid) for seq in orders for cid in seq)
    skipped=0
    for cid in all_cids:
        sm=extract.REGISTRY.get(cid)
        if sm not in represented and not identity(sm):skipped+=1
    return name,dict(eligible=n,direct_unique=len(all_cids),missing_or_unparseable=skipped,queries_with_five_lanes=True,sha256=sha(loc))


class RecoveringExecutor:
    def __init__(self,**kwargs):
        self.executor=ORIGINAL(**kwargs)
    def __enter__(self):
        self.executor.__enter__()
        return self
    def map(self,fn,*jobs,**kwargs):
        if fn is not extract.one:raise ValueError('Unexpected calculation')
        return self.executor.map(cached_or_compute,*jobs,**kwargs)
    def __exit__(self,*args):
        return self.executor.__exit__(*args)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('tag');p.add_argument('--checkpoint',action='store_true');p.add_argument('--workers',type=int,default=1)
    p.add_argument('--input',type=Path);a=p.parse_args();dest=extract.HERE/a.tag
    if a.checkpoint:
        save(dest/'partial_commitment.json',dict(code_sha256=sha(extract.__file__),completed={f.stem:sha(f) for f in sorted(dest.glob('*.npz'))}))
    else:
        partial=read(dest/'partial_commitment.json')
        if partial['code_sha256']!=sha(extract.__file__):raise ValueError('Frozen extraction changed')
        ORIGINAL=extract.ProcessPoolExecutor
        PREFIX=partial['completed']
        extract.ProcessPoolExecutor=RecoveringExecutor
        extract.run(a.tag,a.input or extract.SPECS[a.tag][0],a.workers)
        save(dest/'recovery.json',dict(checkpoint_sha256=sha(dest/'partial_commitment.json'),driver_sha256=sha(__file__),completed_from_checkpoint=len(PREFIX),final_manifest_sha256=sha(dest/'manifest.json')))
