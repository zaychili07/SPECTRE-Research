"""Build measured same-formula training comparisons on previously admitted reference molecules."""
from __future__ import annotations

import gzip
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq
from common162 import read, save, sha
from data163 import within_training_partition

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parents[1]
KEYS = BASE / 'spectre167/adduct/training_keys.txt'
SOURCE = Path('/tmp/r165-21346580-enveda-180-filtered.jsonl.gz')
RAW = re.compile(rb'"inchikey"\s*:\s*"([A-Z]{14})-')
AD = re.compile(rb'"adduct"\s*:\s*"([^"]+)"')
WATER = {'[M-H2O+H]+', '[M-H2O-H]-', '[M-2H2O+H]+'}
INTACT = {'[M+H]+', '[M-H]-'}
SALT = 'SPECTRE R168 same-formula calibration 1'


def token(value):
    return hashlib.sha256((SALT+'|'+value).encode()).hexdigest()


def measurement(r):
    w = np.asarray(r['intensities'], float)
    mz = np.asarray(r['mzs'], float)
    ok = np.isfinite(w) & np.isfinite(mz) & (w>0) & (mz>0)
    if ok.sum()<2:
        return None
    order = np.argsort(mz[ok],kind='stable')
    w = w[ok][order]; mz = mz[ok][order]
    return dict(precursor_mz=float(r['pepmass']), ionization_mode=r['ionmode'].split()[-1].lower(),
                adduct=r['adduct'],instrument_type=r['instrument'],ms2_mzs=mz.tolist(),
                ms2_normalized_intensities=(w/w.max()).tolist(),
                collision_energy_ev=[float(x) for x in re.findall(r'\d+(?:\.\d+)?',r['collision_energies'])])


def main():
    allowed=set(KEYS.read_text().split())
    compounds={}
    forms=defaultdict(list)
    raw_map=defaultdict(set)
    for q in pq.read_table(BASE/'spectre163/work/measured.parquet',columns=['key','keys','form','sm']).to_pylist():
        key=q['key']
        if key not in allowed:
            continue
        compounds[key]=q['sm']; forms[q['form']].append(key)
        for raw in q['keys']:
            if within_training_partition(raw,key):
                raw_map[raw].add(key)
    formulas={k:f for f,ks in forms.items() if len(set(ks))>=3 for k in ks}
    identifiers={raw:next(iter(ks)) for raw,ks in raw_map.items() if len(ks)==1 and next(iter(ks)) in formulas}
    # A disjoint formula defines each training task and avoids repeated isomers across validation folds.
    intact_forms=sorted(set(formulas.values()),key=token)[:1250]
    intact_pool={k for f in intact_forms for k in sorted(set(forms[f]),key=token)[:2]}
    spectra=defaultdict(dict)
    with gzip.open(SOURCE,'rb') as f:
        for line in f:
            rid=RAW.search(line)
            if not rid:
                continue
            key=identifiers.get(rid[1].decode())
            if key is None:
                continue
            match=AD.search(line); ad=match[1].decode() if match else ''
            if ad not in WATER and (ad not in INTACT or key not in intact_pool):
                continue
            r=json.loads(line)
            if not str(r.get('enamine_catalog_id','')).startswith('Z') or r.get('sample_inlet')!='HPLC':
                continue
            q=measurement(r)
            if not q:
                continue
            label='water' if ad in WATER else 'intact'
            slot=ad,tuple(q['collision_energy_ev']); case=spectra[key,label]
            if slot not in case or len(q['ms2_mzs'])>len(case[slot]['ms2_mzs']):
                case[slot]=q
    used=set(); items=[]
    for label,cap in [('water',215),('intact',325)]:
        before=len(items)
        for key,kind in sorted(spectra,key=lambda s:token(s[0]+'|'+s[1])):
            formula=formulas[key]
            if kind!=label or formula in used:
                continue
            other=sorted(set(forms[formula])-{key},key=lambda k:token(key+'|'+k))[:23]
            keys=sorted([key,*other],key=lambda k:token('slate|'+k))
            rows=sorted(spectra[key,label].values(),key=lambda q:(-len(q['ms2_mzs']),q['adduct'],q['collision_energy_ev']))[:4]
            items.append(dict(formula=formula,kind=label,target=keys.index(key),key=key,keys=keys,
                              sm=[compounds[k] for k in keys],rows=rows))
            used.add(formula)
            if len(items)-before>=cap:
                break
    out=ROOT/'comparisons.json.gz'
    with gzip.GzipFile(filename=str(out),mode='wb',mtime=0) as g:
        g.write(json.dumps(items,separators=(',',':')).encode())
    summary=dict(measured_queries=len(items),water=sum(d['kind']=='water' for d in items),
                 intact=sum(d['kind']=='intact' for d in items),memberships=sum(len(d['sm']) for d in items),
                 unique_formulas=len(used),heldout_definition='one deterministic fifth of formula blocks; disjoint target and decoy connectivities',
                 reference_manifest_sha256=sha(KEYS),journal=sha(out),upstream=sha(SOURCE),script_sha256=sha(Path(__file__)))
    save(ROOT/'comparisons.json',summary);print(summary,flush=True)


if __name__=='__main__':
    main()
