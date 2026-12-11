"""Compute and seal aligned fragment evidence on supplied masked spectra and ordered slates."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import argparse, multiprocessing, time
import numpy as np
from rdkit import RDLogger
from common162 import cases,sha,save
from contrast168 import HERE,COLUMNS,observations,raw_support,aggregate

def write_arrays(path,**arrays):
    tmp=path.with_suffix('.tmp.npz')
    np.savez_compressed(tmp,**arrays);tmp.replace(path)

def input_hash():
    return '|'.join(sha(HERE/f) for f in ('contrast168.py','evidence.cpp','evidence.so','protocol.json'))

def process(job):
    c,rows,masked_sha,src,dest,cache,implementation=job
    out=dest/(c+'.npz'); ro=src/(c+'.npz'); reg=sha(ro)
    if out.exists():
        with np.load(out) as old:
            if old['pool_sha256'].item()==reg and old['masked_sha256'].item()==masked_sha and old['implementation'].item()==implementation:
                return c,len(old['sm'])
    with np.load(ro) as z: sm=z['sm']
    scans=observations(rows)
    cached=cache/(c+'.npz');start=0
    if cached.is_file():
        with np.load(cached) as z:
            prefix=z['sm']
            if z['mask'].item()==masked_sha and z['implementation'].item()==implementation and len(prefix)<=len(sm) and np.array_equal(prefix,sm[:len(prefix)]):
                start=len(prefix);old=z['raw']
    raw=raw_support(scans,sm[start:])
    if start:raw=np.concatenate((old,raw)) if len(raw) else old
    if len(sm)>start:write_arrays(cached,sm=sm,raw=raw,mask=masked_sha,implementation=implementation)
    x,s=aggregate(scans,raw,sm)
    if not np.isfinite(x).all():raise ValueError('Nonfinite structure evidence')
    write_arrays(out,sm=sm,x=x,score=s,columns=COLUMNS,pool_sha256=reg,masked_sha256=masked_sha,implementation=implementation)
    return c,len(sm)

def main(mask,pool,out,cache,workers,wait):
    start=time.monotonic();RDLogger.DisableLog('rdApp.*');queries=cases(mask);masked_sha=sha(mask)
    expected=set(queries);remaining=set(queries);out.mkdir(exist_ok=True,parents=True);cache.mkdir(exist_ok=True,parents=True)
    implementation=input_hash();rows=0
    with ProcessPoolExecutor(max_workers=workers,mp_context=multiprocessing.get_context('fork')) as ex:
        while remaining:
            ready=sorted(c for c in remaining if (pool/(c+'.npz')).is_file())
            if not ready:
                if not wait:raise FileNotFoundError('Missing candidate slates: '+str(sorted(remaining)))
                time.sleep(2);continue
            jobs=[(c,queries[c],masked_sha,pool,out,cache,implementation) for c in ready]
            for c,n in ex.map(process,jobs,chunksize=1):
                remaining.remove(c);rows+=n;done=len(expected)-len(remaining)
                if done%12==0:print(done,'queries;',round(time.monotonic()-start,1),'seconds',flush=True)
    save(out/'manifest.json',dict(masked_sha256=masked_sha,implementation=implementation,files={c:sha(out/(c+'.npz')) for c in sorted(expected)},
                                 input_files={c:sha(pool/(c+'.npz')) for c in sorted(expected)},queries=len(expected),candidates=rows,
                                 columns=COLUMNS,elapsed_seconds=round(time.monotonic()-start,2)))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--mask',type=Path,required=True);p.add_argument('--pool',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--cache',type=Path);p.add_argument('--workers',type=int,default=2);p.add_argument('--await-pool',action='store_true');a=p.parse_args()
    main(a.mask,a.pool,a.out,a.cache or a.out/'cache',a.workers,a.await_pool)
