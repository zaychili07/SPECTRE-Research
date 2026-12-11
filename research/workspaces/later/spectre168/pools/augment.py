"""Append measured-reference proposals to an immutable R168 core slate."""
import argparse
import gzip
import json
from itertools import zip_longest
from pathlib import Path

import numpy as np
from rdkit import RDLogger
from common162 import identity, read, save, sha
from retrieval148 import StructureReader
from build import BASE, CAT, HERE, LIMIT, ROUTES, SPECS, atomic_npz, sorted_decode


def augment_case(core, measured_orders, coarse, native, reader):
    measured_tables = []
    for cids in measured_orders:
        if len(set(cids))!=len(cids):
            raise ValueError('Duplicate measured CID')
        measured_tables.append({int(cid):i for i,cid in enumerate(cids,1)})
    rows = {k:core[k].tolist() for k in core}
    rows['measured_only_rank'] = [0]*len(rows['sm'])
    columns = ('measured_rank', 'measured_only_rank')
    by_key = {identity(s):i for i,s in enumerate(rows['sm'])}
    if None in by_key or len(by_key)!=len(rows['sm']):
        raise ValueError('Invalid core roster')
    for i,cid in enumerate(rows['cid']):
        for name,tab in zip(columns,measured_tables):
            rows[name][i] = tab.get(int(cid),0)
    nat={}
    for j,s in enumerate(native,1):
        k=identity(s)
        if k:nat.setdefault(k,j)
    lookup={method:{int(cid):i for i,cid in enumerate(coarse[method],1)} for method in ROUTES}
    n0=len(rows['sm'])
    previous=0
    for depth in (160,320,640,1000):
        slices=[cids[previous:depth] for cids in measured_orders]
        decoded=sorted_decode(reader,(cid for seq in slices for cid in seq))
        resolved={cid:identity(s) for cid,s in decoded.items() if s}
        for raw_pair in zip_longest(*slices):
            for lane,raw in enumerate(raw_pair):
                if raw is None:continue
                cid=int(raw); k=resolved.get(cid)
                if not k:continue
                i=by_key.get(k)
                if i is None:
                    if len(rows['sm'])>=LIMIT:continue
                    i=len(rows['sm']);by_key[k]=i
                    values=dict(sm=decoded[cid],cid=cid,key=k[0],source=('measured','measured_only')[lane],
                                head_rank=0,native_rank=nat.get(k,0),forward_rank=lookup['forward_mass'].get(cid,0),
                                blend_rank=lookup['blend'].get(cid,0),forward_only_rank=lookup['forward'].get(cid,0),
                                measured_rank=0,measured_only_rank=0)
                    for name,value in values.items():rows[name].append(value)
                for name,tab in zip(columns,measured_tables):
                    value=tab.get(cid,0)
                    if value and (not rows[name][i] or value<rows[name][i]):rows[name][i]=value
        previous=depth
        if len(rows['sm'])>=LIMIT:break
    result={k:np.asarray(v,dtype=None if k in ('sm','source','key') else 'i4' if k=='measured_only_rank' else core[k].dtype)
            for k,v in rows.items()}
    for name in core:
        if name!='measured_rank' and not np.array_equal(core[name],result[name][:n0]):
            raise RuntimeError('Core prefix changed')
    return result


def run(tag, work, measured):
    RDLogger.DisableLog('rdApp.*')
    core_path=HERE/tag;out=HERE/'augmented'/tag;out.mkdir(parents=True,exist_ok=True)
    initial=read(core_path/'manifest.json')
    with gzip.open(work/'index/fronts.json.gz','rt') as fin:fronts=json.load(fin)
    if sha(work/'index/fronts.json.gz')!=initial['native_sha256']:
        raise ValueError('Native roster changed')
    cache=(SPECS[tag][2] if tag in SPECS else None) or core_path/'coarse'
    reader=StructureReader(CAT);inputs={};files={}
    for n,name in enumerate(sorted(initial['files']),1):
        c=Path(name).stem;last=measured/name
        if sha(core_path/name)!=initial['files'][name] or sha(cache/name)!=initial['coarse'][c]:
            raise ValueError('Core or projected ranks changed')
        with np.load(core_path/name) as z:core=dict(z)
        with np.load(cache/name) as z:coarse=dict(z)
        with np.load(last) as z:measured_orders=[z[key][:1000] for key in ('cid','local_cid')]
        result=augment_case(core,measured_orders,coarse,fronts[c],reader)
        atomic_npz(out/name,result);files[name]=sha(out/name);inputs[name]=sha(last)
        if n==1 or n%8==0:print(tag,n,len(result['sm']),flush=True)
    save(out/'manifest.json',dict(panel=tag,queries=len(files),code_sha256=sha(__file__),
         core_sha256=sha(core_path/'manifest.json'),measured_path=str(measured),measured=inputs,files=files))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('panel');p.add_argument('--input',type=Path);p.add_argument('--measured',type=Path)
    args=p.parse_args()
    run(args.panel,args.input or SPECS[args.panel][0],args.measured or BASE/'spectre168/wide'/args.panel)
