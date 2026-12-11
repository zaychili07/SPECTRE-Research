"""Apply the two frozen R168 routes to opaque R166 work and the published R167 heads."""
import argparse
import csv
import gzip
import json
import time
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace

import numpy as np
import pyarrow.parquet as pq
from rdkit import RDLogger
from common162 import cases, identity, read_orders, save, sha
from retrieval148 import PubCatalog, StructureReader
from score import score_case
from neighbor import Reference
import predict as projection
from build import ROUTES, compact_case
from augment import augment_case
from contrast168 import score_slate
from chemical import design
from vertex import order, probability

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
WATER = {'[M-H2O+H]+', '[M-H2O-H]-', '[M-2H2O+H]+'}


def admit(original, reranked, proposals):
    known = {identity(s) for s in original}
    entering = {i:s for i,s in enumerate(proposals) if identity(s) not in known}
    if len(entering) > 3:
        raise ValueError('Proposal budget exceeded')
    kept = {identity(s) for s in original[:25-len(entering)]}
    remaining = iter(s for s in reranked if identity(s) in kept)
    return [entering[i] if i in entering else next(remaining) for i in range(25)]


def physical(rows, head, native, measured, reader, weights, model):
    rt = projection.rt
    if rt.mass_offsets(rt.PUB,rows):
        cids, values, _ = projection.score_all(rows)
        coarse = {k:cids[rt.ranked(values[k])[:1000]] for k in ROUTES}
    else:
        coarse = {k:np.empty(0,'i8') for k in ROUTES}
    core = compact_case(head,native,coarse,reader)
    slate = augment_case(core,measured,coarse,native,reader)
    graph, _ = score_slate(rows,slate['sm'])
    # Outside all registered water-loss adducts, hydration.features returns exactly zero.
    hydration = np.zeros((len(graph),10),dtype=float)
    evidence = design(graph.astype(float),hydration,False) @ weights
    columns = ('head_rank','native_rank','forward_rank','blend_rank','measured_rank','measured_only_rank')
    prior = np.column_stack([probability(slate[name]) for name in columns])
    q = SimpleNamespace(sm=slate['sm'],prior=prior,signals=evidence[:,None])
    return q.sm[order(q,None,model)].tolist()


def opaque_mapping(test, masked):
    cols=['molecule_id','spectrum_id']
    src=pq.read_table(test,columns=cols).to_pylist()
    internal=pq.read_table(masked,columns=cols).to_pylist()
    names={}
    for s,r in zip(src,internal,strict=True):
        if s['spectrum_id'] != r['spectrum_id']:
            raise ValueError('Published and opaque spectra are misaligned')
        k,v=str(r['molecule_id']),str(s['molecule_id'])
        if names.setdefault(k,v)!=v:
            raise ValueError('Ambiguous opaque molecule mapping')
    if len(set(names.values()))!=len(names):
        raise ValueError('The public-to-internal mapping is not one-to-one')
    return names


def predict(test,work,r167,out):
    RDLogger.DisableLog('rdApp.*')
    start=time.monotonic()
    config=json.loads((HERE/'selected.json').read_text())
    if (config['water'],config['other']) != ('measured','reference/.88/1/open'):
        raise ValueError('Unsupported frozen model')
    masked=work/'masked.parquet'
    ids=opaque_mapping(test,masked)
    heads=read_orders(r167)
    if set(heads)!=set(ids.values()):raise ValueError('R167 coverage mismatch')
    with gzip.open(work/'index/fronts.json.gz','rt') as f:native=json.load(f)
    rt=projection.rt
    rt.PUB=PubCatalog(rt.CAT)
    rt.FPID=np.load(work/'fp/ids.npy',mmap_mode='r')
    rt.FPMAT=np.load(work/'fp/morgan.npy',mmap_mode='r')
    reader=StructureReader(rt.CAT)
    ref=Reference()
    with np.load(STUDY/'calibration/model.npz') as z:weights=z['all_examples']
    evidence=cases(masked)
    if set(native)!=set(ids) or set(evidence)!=set(ids):raise ValueError('Masked coverage mismatch')
    routes={'measured':0,'reference':0}
    ranked={}
    for k in sorted(ids):
        s=ids[k];h=heads[s];rows=evidence[k]
        with TemporaryDirectory(dir=work) as temp:
            folder=Path(temp)
            arms,_=score_case(k,rows,h,ref,rt.PUB,rt.FPID,rt.FPMAT,reader,folder)
            if any(r['adduct'] in WATER for r in rows):
                ranked[s]=admit(h,arms['head035'],arms['select070'])
                routes['measured']+=1
            else:
                with np.load(folder/(k+'.npz')) as z:measured=[z[n][:1000] for n in ('cid','local_cid')]
                ranked[s]=physical(rows,h,native[k],measured,reader,weights,config['other'])
                routes['reference']+=1
        normalized={identity(v) for v in ranked[s]}
        if len(ranked[s])!=25 or len(normalized)!=25 or None in normalized:raise ValueError('Invalid top 25')
        if len(ranked)%10==0:print('Ranked',len(ranked),'of',len(ids),flush=True)
    tmp=out.with_suffix('.tmp')
    with tmp.open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n');writer.writerow(['molecule_id','smiles'])
        for k in sorted(ids):writer.writerow([ids[k],';'.join(ranked[ids[k]])])
    tmp.replace(out)
    report=dict(policy_sha256=config['policy_sha256'],raw_sha256=sha(test),output_sha256=sha(out),routes=routes,seconds=round(time.monotonic()-start,3))
    save(work/'r168_receipt.json',report)
    print(report,flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    for name in ('test','work','r167','out'):parser.add_argument('--'+name,type=Path,required=True)
    args=parser.parse_args();predict(args.test,args.work,args.r167,args.out)
