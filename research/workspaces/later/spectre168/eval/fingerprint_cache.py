"""Warm only masked precursor-compatible CID fingerprints and slice the verified exact subset."""
import argparse
import json
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from common152 import CAT
from common156 import sha,save,BASE
from predict151 import read_test
from retrieval148 import PubCatalog
import public154

HERE=Path(__file__).resolve().parent
GEN='RDKit radius 2, 1024 bits on the concrete catalog record'

def ids_for(mask):
    qs=read_test(mask)
    p=PubCatalog(CAT)
    spans=[(a,b) for rows in qs.values() for a,b in public154.mass_offsets(p,rows)]
    return np.unique(np.concatenate([p.members[a:b] for a,b in spans])),len(qs)

def make(mask,dest,workers,warm):
    ids,n=ids_for(mask)
    expected=sha(mask)
    out=dest/'index.json'
    if out.exists():
        j=json.loads(out.read_text())
        if j['input_mask_sha256']!=expected or sha(dest/'morgan.npy')!=j['fingerprints_sha256']:
            raise ValueError('Existing fingerprint cache differs')
        return
    dest.mkdir(parents=True,exist_ok=True)
    fp=np.lib.format.open_memmap(dest/'morgan.npy',mode='w+',dtype='u1',shape=(len(ids),128))
    known=np.zeros(len(ids),dtype=bool);sources={}
    if warm:parents=[warm]
    else:
        parents=[BASE/'spectre167/confirmation/warm_fp',BASE/'spectre167/confirmation/work/fp',BASE/'spectre166/panel/fp',
                 BASE/'spectre166/external/full_panel/fp',BASE/'spectre165/prospective/panel/fp']
    for path in parents:
        if not (path/'index.json').is_file():continue
        j=json.loads((path/'index.json').read_text())
        if j['generation']!=GEN:raise ValueError('Conflicting fingerprint generator')
        f1=path/'ids.npy';f2=path/'morgan.npy'
        if sha(f1)!=j['ids_sha256'] or sha(f2)!=j['fingerprints_sha256']:raise ValueError('Fingerprint source changed')
        lookup=np.load(f1,mmap_mode='r');bits=np.load(f2,mmap_mode='r')
        missing=np.flatnonzero(~known)
        offsets=np.minimum(lookup.searchsorted(ids[missing]),len(lookup)-1)
        hits=ids[missing]==lookup[offsets]
        found=missing[hits]
        fp[found]=bits[offsets[hits]];known[found]=True
        sources[str(path.relative_to(BASE))]={'reused':len(found),'index_sha256':sha(path/'index.json')}
        if known.all():break
    missing=np.flatnonzero(~known)
    print('CID rows:',len(ids),'uncached:',len(missing),flush=True)
    if len(missing):
        public154.IDS=ids[missing];work=dest/'missing.tmp.npy'
        public154.OUTFP=np.lib.format.open_memmap(work,mode='w+',dtype='u1',shape=(len(missing),128))
        block=public154.IDS//4096
        edge=np.r_[0,np.flatnonzero(block[1:]!=block[:-1])+1,len(block)]
        jobs=((int(a),int(b),int(block[a])) for a,b in zip(edge,edge[1:]) if b>a)
        with ProcessPoolExecutor(max_workers=workers,mp_context=mp.get_context('fork'),initializer=public154.open_worker) as ex:
            completed=0
            for i,k in enumerate(ex.map(public154.work_block,jobs,chunksize=32)):
                completed+=k
                if i%4000==0:print('computed',completed,flush=True)
        for s in range(0,len(missing),50000):fp[missing[s:s+50000]]=public154.OUTFP[s:s+50000]
        del public154.OUTFP; work.unlink()
    np.save(dest/'ids.npy',ids);fp.flush();del fp
    save(out,dict(input_mask_sha256=expected,queries=n,cids=len(ids),generation=GEN,frozen_sources=sources,
                  computed_from_catalog=len(missing),ids_sha256=sha(dest/'ids.npy'),fingerprints_sha256=sha(dest/'morgan.npy')))
    print('ready',len(ids),sha(out),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mask',type=Path);p.add_argument('dest',type=Path);p.add_argument('--workers',type=int,default=2);p.add_argument('--warm',type=Path)
    a=p.parse_args();make(a.mask,a.dest,a.workers,a.warm)
