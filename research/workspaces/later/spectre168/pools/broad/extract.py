"""Run the frozen structural screen on the union of five 1,000-CID rank streams."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import argparse,multiprocessing as mp,time
import numpy as np
from rdkit import RDLogger
from common162 import cases,identity,read,save,sha
from build import HERE as POOLS,CAT,SPECS,ROUTES,atomic_npz,sorted_decode
from retrieval148 import StructureReader
from features import HERE,COLUMNS,score_slate

LANES=('forward_mass','blend','forward','measured','measured_only')


def one(job):
    name,rows,core,orders,output=job
    with np.load(core) as f:
        smiles=f['sm'].tolist(); source=f['source'].tolist();head=f['head_rank'];native=f['native_rank']
    headsize=len(smiles)
    index={identity(s):i for i,s in enumerate(smiles)}
    linked={}; skipped=0; route_ranks=[{} for _ in orders]
    for j,seq in enumerate(orders):
        for r,raw in enumerate(seq,1):
            cid=int(raw)
            if cid not in linked:
                sm=REGISTRY.get(cid);key=identity(sm) if sm else None
                if not key: linked[cid]=-1;skipped+=1;continue
                idx=index.get(key)
                if idx is None:
                    idx=len(smiles);index[key]=idx;smiles.append(sm)
                linked[cid]=idx
            i=linked[cid]
            if i>=0:route_ranks[j].setdefault(i,r)
    n=len(smiles);rank=np.zeros((n,len(LANES)),'i4')
    for j,v in enumerate(route_ranks):
        for i,r in v.items():rank[i,j]=r
    if len(index)!=n or None in index:raise ValueError('Roster identity ambiguity')
    x=score_slate(rows,smiles)
    if np.any(~np.isfinite(x)):raise ValueError('Invalid feature')
    loc=output/(name+'.npz')
    atomic_npz(loc,dict(sm=np.asarray(smiles),key=np.asarray([k[0] for k in index]),x=x.astype('f4'),rank=rank,
        head_rank=np.pad(head,(0,n-headsize)),native_rank=np.pad(native,(0,n-headsize)),augmented=np.arange(n)<headsize))
    return name,dict(eligible=n,direct_unique=len(linked),missing_or_unparseable=skipped,queries_with_five_lanes=True,sha256=sha(loc))


def run(tag,work,workers):
    global REGISTRY
    RDLogger.DisableLog('rdApp.*');start=time.monotonic();out=HERE/tag;out.mkdir(exist_ok=True)
    core=POOLS/'augmented'/tag;manifest=read(core/'manifest.json');q=cases(work/'masked.parquet')
    original=(SPECS[tag][2] if tag in SPECS else None) or POOLS/tag/'coarse'
    wide=POOLS.parent/'wide'/tag;jobs=[]; allids=set(); sources={}
    for name,rows in sorted(q.items()):
        filename=name+'.npz';cf=core/filename;wc=wide/filename;oc=original/filename
        if sha(cf)!=manifest['files'][filename] or sha(wc)!=manifest['measured'][filename]:raise ValueError('Augmented inputs changed')
        with np.load(oc) as a, np.load(wc) as b:
            ranks=[a[k] for k in ROUTES]+[b['cid'],b['local_cid']]
        for seq in ranks:
            if len(seq)>1000 or len(set(seq))!=len(seq):raise ValueError('Duplicate source CID')
            allids.update(map(int,seq))
        jobs.append((name,rows,cf,ranks,out));sources[name]=dict(coarse=sha(oc),measured=sha(wc))
    REGISTRY=sorted_decode(StructureReader(CAT),allids)
    print(tag,'decoded',len(allids),'unique CIDs in',round(time.monotonic()-start,1),'s',flush=True)
    hits={}
    with ProcessPoolExecutor(max_workers=workers,mp_context=mp.get_context('fork')) as pool:
        for c,d in pool.map(one,jobs,chunksize=1):
            hits[c]=d
            if len(hits)==1 or len(hits)%8==0:print(tag,len(hits),d['eligible'],round(time.monotonic()-start,1),'s',flush=True)
    save(out/'manifest.json',dict(panel=tag,mask_sha256=sha(work/'masked.parquet'),augmented_sha256=sha(core/'manifest.json'),
        protocol_sha256=sha(HERE/'protocol.json'),code={p.name:sha(p) for p in [Path(__file__),HERE/'features.py',HERE/'bridge.so',HERE/'bridge.cpp']},
        lane_order=LANES,columns=COLUMNS,sources=sources,queries=hits,unique_CIDs=len(allids),seconds=round(time.monotonic()-start,2)))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('panel');p.add_argument('--input',type=Path);p.add_argument('--workers',type=int,default=2);a=p.parse_args()
    run(a.panel,a.input or SPECS[a.panel][0],a.workers)
