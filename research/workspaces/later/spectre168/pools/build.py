"""Assemble supplier-independent R168 molecular slates from measured, frozen inputs."""
import argparse
import gzip
import json
from itertools import zip_longest
from pathlib import Path

import numpy as np
from rdkit import RDLogger
from common162 import cases, identity, read, read_orders, save, sha
from retrieval148 import PubCatalog, StructureReader

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1]
CAT = BASE/'spectre163/work/catalog'
R167 = BASE/'spectre167'
SPECS = {
    'AP': (BASE/'spectre166/panel', R167/'adduct/orders/internal/strong.csv', R167/'projection/internal/coarse'),
    'AQ': (BASE/'spectre166/external/full_panel', R167/'adduct/orders/external/strong.csv', R167/'projection/external_full/coarse'),
    'AR': (R167/'confirmation/work', R167/'confirmation/predictions/r167.csv', None)
}
N_HEAD = 25
N_NATIVE = 65
CORE = 224
LIMIT = 280
ROUTES = ('forward_mass', 'blend', 'forward')


def atomic_npz(path, values):
    tmp = path.with_suffix('.part')
    with tmp.open('wb') as f:
        np.savez_compressed(f, **values)
    if path.exists():
        with np.load(path) as old:
            if set(values) != set(old.files) or any(not np.array_equal(old[k], a) for k,a in values.items()):
                raise RuntimeError(f'Existing output differs: {path}')
        tmp.unlink()
    else:
        tmp.replace(path)


def coarse_orders(work, fallback_cache, out):
    qs = cases(work/'masked.parquet')
    if fallback_cache:
        lock = read(R167/'projection/lock.json')['files']
        for q in qs:
            target = fallback_cache/(q+'.npz')
            if sha(target) != lock[str(target.relative_to(R167/'projection'))]:
                raise ValueError('Historical projected order differs from its commitment')
        return fallback_cache
    import predict as projection
    rt = projection.rt
    rt.PUB = PubCatalog(CAT)
    rt.FPID = np.load(work/'fp/ids.npy',mmap_mode='r')
    rt.FPMAT = np.load(work/'fp/morgan.npy',mmap_mode='r')
    dst = out/'coarse'
    dst.mkdir(exist_ok=True)
    for q, rows in sorted(qs.items()):
        cids, scores, _ = projection.score_all(rows)
        atomic_npz(dst/(q+'.npz'),{k:cids[rt.ranked(scores[k])[:1000]] for k in ROUTES})
    return dst


def sorted_decode(reader, all_ids):
    return {i:reader.smiles(i) for i in sorted(set(map(int, all_ids)))}


def compact_case(head, native, orders, reader):
    # All numeric ranks are one-based. The saved identity is also the key used to join conformers/salts.
    native_ranks = {}
    for i, s in enumerate(native,1):
        k = identity(s)
        if k:
            native_ranks.setdefault(k, i)
    if len(head)!=25 or len({identity(s) for s in head})!=25 or any(not identity(s) for s in head):
        raise ValueError('Invalid incumbent roster')
    seen = {}
    sm = []
    cids = []
    route = []
    native_index = []

    def add(s, k, cid, reason):
        if not k or k in seen:
            return
        seen[k] = len(sm)
        sm.append(s); cids.append(cid); route.append(reason); native_index.append(native_ranks.get(k,0))

    for s in head:
        add(s,identity(s),0,'head')
    for s in native:
        if len(sm)>=N_NATIVE:
            break
        add(s,identity(s),0,'native')
    # Decode progressively. Stop at a masked/observable slate budget, independent of outcomes.
    depth = 0
    identity_by_cid = {}
    rank_tables = [{int(cid):i for i,cid in enumerate(orders[r],1)} for r in ROUTES]
    for stop in (160,320,640,1000):
        window = [orders[k][depth:stop] for k in ROUTES]
        decoded = sorted_decode(reader, (cid for seq in window for cid in seq))
        for triple in zip_longest(*window):
            for j, cid in enumerate(triple):
                if cid is None:continue
                cid = int(cid)
                if cid not in identity_by_cid:
                    identity_by_cid[cid] = identity(decoded[cid])
                k = identity_by_cid[cid]
                if k and k in seen and cids[seen[k]]==0:
                    cids[seen[k]]=cid
                if len(sm)<CORE:
                    add(decoded[cid],k,cid,ROUTES[j])
        depth = stop
        if len(sm)>=CORE:
            break
    ranks = np.zeros((len(sm), len(ROUTES)),np.int32)
    for cid,k in identity_by_cid.items():
        if k not in seen:continue
        i=seen[k]
        for j,t in enumerate(rank_tables):
            value=t.get(cid,0)
            if value and (not ranks[i,j] or value<ranks[i,j]):
                ranks[i,j]=value
    return dict(sm=np.asarray(sm), key=np.asarray([k[0] for k in seen]),
                cid=np.asarray(cids,'i8'), head_rank=np.r_[np.arange(1,26),np.zeros(len(sm)-25)].astype('i4'),
                native_rank=np.asarray(native_index,'i4'), forward_rank=ranks[:,0], blend_rank=ranks[:,1],
                forward_only_rank=ranks[:,2], source=np.asarray(route), measured_rank=np.zeros(len(sm),'i4'))


def run(tag, work, head_path, historical=None):
    RDLogger.DisableLog('rdApp.*')
    out = HERE/tag;out.mkdir(exist_ok=True)
    head = read_orders(head_path); queries=cases(work/'masked.parquet')
    with gzip.open(work/'index/fronts.json.gz','rt') as f:
        fronts = json.load(f)
    if set(head)!=set(queries) or set(fronts)!=set(queries):raise ValueError('Masked inputs disagree')
    coarse = coarse_orders(work,historical,out)
    reader = StructureReader(CAT)
    sources={}; files={}
    for i,q in enumerate(sorted(queries),1):
        p=coarse/(q+'.npz')
        with np.load(p) as z: orders={k:z[k] for k in ROUTES}
        slate=compact_case(head[q],fronts[q],orders,reader)
        path=out/(q+'.npz');atomic_npz(path,slate);files[path.name]=sha(path);sources[q]=sha(p)
        if i==1 or i%8==0:print(tag,i,len(slate['sm']),flush=True)
    save(out/'manifest.json',dict(panel=tag,queries=len(head),head_sha256=sha(head_path),masked_sha256=sha(work/'masked.parquet'),
       native_sha256=sha(work/'index/fronts.json.gz'),fp_index_sha256=sha(work/'fp/index.json'),
       projection_sha256=sha(R167/'projection/predict.py'),projection_models={str(j):sha(R167/f'projection/model{j}.npz') for j in (0,1)},
       spectrum_to_fingerprint_sha256=sha(R167/'rescue/run.py'),code_sha256=sha(__file__),protocol_sha256=sha(HERE/'protocol.json'),coarse=sources,files=files))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('panel')
    parser.add_argument('--input',type=Path)
    parser.add_argument('--head',type=Path)
    args=parser.parse_args()
    if args.input is None and args.head is None:
        run(args.panel,*SPECS[args.panel])
    elif args.input and args.head:
        run(args.panel,args.input,args.head)
    else:parser.error('Supply --input and --head together')
