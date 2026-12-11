"""Audit R168 training and development structures before and after the panel commitment."""
import argparse
import csv
import gzip
import hashlib
import json
from collections import Counter
from pathlib import Path

import numpy as np
from rdkit import Chem, RDLogger

from common162 import identity, read, save, sha
from identities import composition
from retrieval148 import StructureReader

P=Path(__file__).resolve().parent
R=P.parents[1]
BASE=P.parents[2]


def inputs():
    paths=set()
    roots=(R/'pools',R/'wide',R/'dehydrated',R/'contrast',R/'calibration',R/'ranker')
    for root in roots:
        for path in root.rglob('*.npz'):
            if len(path.stem)==5 and path.name.startswith(('AP','AQ','AR')):
                paths.add(path)
        for path in root.rglob('*.csv'):
            if any(x in path.parts for x in ('AP','AQ','AR')):
                paths.add(path)
        paths.update(root.rglob('*training_keys.txt'))
    for path in (R/'calibration/comparisons.json.gz',R/'dehydrated/reference.json.gz',BASE/'spectre167/adduct/training_keys.txt'):
        if path.exists():paths.add(path)
    return {str(path.relative_to(BASE)):path for path in sorted(paths)}


def gather(reg):
    cids=set(); smiles=set(); keys=set(); counts=Counter()
    for name,path in reg.items():
        if path.suffix=='.txt':keys.update(path.read_text().splitlines());continue
        if path.suffix=='.csv':
            with path.open() as f:
                for row in csv.DictReader(f):
                    if row.get('smiles'):smiles.update(row['smiles'].split(';'))
            continue
        if path.suffix=='.gz':
            table=json.load(gzip.open(path))
            if path.name=='reference.json.gz':
                for row in table:
                    keys.add(row['key']);smiles.add(row['sm']);smiles.update(row['alts'])
                counts['water_loss_training_queries']=len(table)
            else:
                for row in table:
                    smiles.update(row['sm']);keys.update(row['keys'])
                counts['independent_calibration_queries']=len(table)
            continue
        with np.load(path,allow_pickle=False) as z:
            for attr in ('sm','smiles','head','novel'):
                if attr in z.files:smiles.update(str(s) for s in z[attr].ravel())
            for attr in ('key','keys'):
                if attr in z.files:keys.update(str(k) for k in z[attr].ravel())
            if name.startswith('spectre168/wide/'):
                for attr in ('cid','local_cid'):
                    if attr in z.files:cids.update(map(int,z[attr].ravel()))
    return cids,smiles,keys,counts


def match_inputs(reg, staged, include_cids=True):
    target={alias:k for k,rs in staged.items() for alias in (k,rs[0]['norm'])}
    comps={composition(r['smiles']) for rs in staged.values() for r in rs}
    cids,struct,keys,counts=gather(reg)
    found={target[k] for k in keys&target.keys()}
    def match(s):
        if s and composition(s) in comps:
            m=Chem.MolFromSmiles(s);k=identity(s)
            if m is not None and k:
                return {target[v] for v in (k[0],Chem.MolToInchiKey(m)[:14]) if v in target}
        return set()
    for s in struct:found.update(match(s))
    nfound=len(found)
    if include_cids and cids:
        reader=StructureReader(BASE/'spectre163/work/catalog')
        for c in sorted(cids):
            raw=reader.smiles(c)
            if raw and raw not in struct:
                struct.add(raw);found.update(match(raw))
    return dict(excluded=sorted(found),nominated=len(staged),explicit_smiles_or_key_matches=nfound,
        distinct_raw_normalized_fit_or_candidate_keys=len(keys),total_concrete_structures_scanned=len(struct),
        additional_R168_wide_coarse_CIDs=len(cids),checks=dict(counts))


def check(post=False, extra=False):
    RDLogger.DisableLog('rdApp.*');staged=json.load(gzip.open(P/'strict/staged.json.gz'))
    reg=inputs()
    if extra:reg={n:p for n,p in reg.items() if p.suffix=='.csv' or p.name=='reference.json.gz'}
    manifest={name:sha(path) for name,path in reg.items()}
    digest=hashlib.sha256(json.dumps(manifest,sort_keys=True).encode()).hexdigest()
    prev=P/'strict/r168_fit_exposure.json'
    if post and prev.exists() and read(prev).get('input_manifest_sha256')==digest:
        out=read(prev)
    else:
        out=match_inputs(reg,staged)
    out.update(input_files=len(manifest),input_manifest_sha256=digest,
        scope='All available R168 AP/AQ/AR candidate arrays and emitted ranking CSVs with explicit structures. R168 wide top-1000 and local top-1000 CIDs per query. Measured calibration comparisons, water-loss references, and admissible supervised structural references. All-CID unlabeled inference arrays are excluded.')
    if post:
        for folder in ('full_panel','original_full_panel'):
            known=read(P/folder/'private/answers.json');found=set(out['excluded'])
            out[folder+'_overlaps']=sum(bool({r['key'],*r['raw_keys']}&found) for r in known.values())
            out[folder+'_split_sha256']=sha(P/folder/'split.json')
        save(P/'fit_overlap_after.json',{k:v for k,v in out.items() if k!='excluded'})
    prefix='r168_fit_after' if post else ('r168_extra_exposure' if extra else 'r168_fit_exposure')
    save(P/'strict'/(prefix+'_inputs.json'),manifest)
    save(P/'strict'/(prefix+'.json'),out)
    print('Fit/slate inputs',len(manifest),'coarse CIDs',out['additional_R168_wide_coarse_CIDs'],'staged matches',len(out['excluded']),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser();group=parser.add_mutually_exclusive_group()
    group.add_argument('--after',action='store_true');group.add_argument('--extra',action='store_true')
    args=parser.parse_args();check(post=args.after,extra=args.extra)
