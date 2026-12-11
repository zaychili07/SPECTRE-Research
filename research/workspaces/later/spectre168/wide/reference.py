"""Measured product ions from the frozen historical Enveda structure partition."""
import argparse
import gzip
import json
import re
from collections import Counter
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq
from rdkit import RDLogger
from common162 import BASE, save, sha
from data163 import WORK, within_training_partition
from spectra156 import structure
from feature import MASS

HERE = Path(__file__).resolve().parent
TRAINING = BASE/'spectre167/adduct/training_keys.txt'
SOURCE = Path('/tmp/r165-21346580-enveda-180-filtered.jsonl.gz')
RAW_KEY = re.compile(rb'"inchikey":"([A-Z]{14})-')
ADDUCTS = tuple(MASS)
LIMIT = 40


def peaks(mz, intensity, precursor):
    """Remove precursor, isotopologues and obvious additive clusters, keeping real fragments."""
    mz = np.asarray(mz, dtype='f8')
    intensity = np.asarray(intensity, dtype='f8')
    keep = np.isfinite(mz) & np.isfinite(intensity) & (intensity > 0) & (mz > 10) & (mz < precursor - 1.51)
    mz, intensity = mz[keep], intensity[keep]
    selected = np.argsort(-intensity, kind='stable')[:LIMIT]
    selected = selected[np.argsort(mz[selected], kind='stable')]
    return mz[selected], intensity[selected]


def build(source):
    RDLogger.DisableLog('rdApp.*')
    allowed = set(TRAINING.read_text().splitlines())
    known = {}
    for r in pq.read_table(WORK/'measured.parquet', columns=['key','keys']).to_pylist():
        if r['key'] in allowed:
            for alias in r['keys']:
                if within_training_partition(alias, r['key']):
                    known.setdefault(alias, set()).add(r['key'])
    aliases = {k: next(iter(v)) for k,v in known.items() if len(v)==1}
    groups, keys, fps, rows = {}, [], [], []
    water = set()
    with gzip.open(source, 'rb') as f:
        for line in f:
            m = RAW_KEY.search(line)
            if m is None or (key := aliases.get(m.group(1).decode())) is None:
                continue
            record = json.loads(line)
            ad = record['adduct'].upper()
            if ad not in ADDUCTS or record.get('charge') != '1'+ad[-1]:
                continue
            p = float(record['pepmass'])
            mz,w = peaks(record['mzs'], record['intensities'], p)
            if len(mz) < 2:
                continue
            if key not in groups:
                groups[key]=len(keys)
                keys.append(key)
                fps.append(structure(record['smiles'])[0][:128])
            raw_e = re.findall(r'\d+(?:\.\d+)?', str(record.get('collision_energies','')))
            e = np.mean([float(v) for v in raw_e]) if raw_e else -1.
            rows.append((groups[key], ADDUCTS.index(ad), p, e, mz, w))
            if 'H2O' in ad:
                water.add(key)
    n=len(rows)
    mz = np.zeros((n,LIMIT),'f4')
    wt = np.zeros_like(mz)
    for i,(_,_,_,_,m,w) in enumerate(rows):
        mz[i,:len(m)]=m
        wt[i,:len(w)]=w / np.max(w)
    group,ad,prec,e = (np.asarray([r[i] for r in rows],dtype=t) for i,t in enumerate(('i4','i2','f4','f4')))
    bank=HERE/'bank.npz'
    np.savez_compressed(bank, keys=np.asarray(keys), fp=np.asarray(fps), group=group, ad=ad, prec=prec, energy=e, mz=mz, wt=wt)
    save(HERE/'reference.json', dict(method='Frozen historical reference membership with genuine July fragment measurements. No evaluation identities or query outcomes used.', training_manifest_sha256=sha(TRAINING), allowed_molecules=len(allowed), molecules=len(keys), scans=n, water_loss_molecules=len(water), adduct_scan_counts={ADDUCTS[j]:int((ad==j).sum()) for j in range(len(ADDUCTS))}, source_sha256=sha(source), bank_sha256=sha(bank)))
    print('Reference molecules/scans/water',len(keys),n,len(water),flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--training-jsonl',type=Path,default=SOURCE)
    build(parser.parse_args().training_jsonl)
