"""Select water-loss reference scans using only the frozen historical training identities."""
import gzip
import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path

import pyarrow.parquet as pq
from common162 import BASE, save, sha
from data163 import within_training_partition

HERE = Path(__file__).resolve().parent
WATER = {'[M-H2O+H]+', '[M-2H2O+H]+', '[M-H2O-H]-'}
ADDUCT = re.compile(rb'"adduct":"([^"]+)"')
RAW = re.compile(rb'"inchikey":"([A-Z]{14})-')
SOURCE = Path('/tmp/r165-21346580-enveda-180-filtered.jsonl.gz')
MANIFEST = BASE / 'spectre167/adduct/training_keys.txt'
REF = BASE / 'spectre163/work/measured.parquet'

def main():
    allowed = set(MANIFEST.read_text().splitlines())
    source = pq.read_table(REF, columns=['key','keys','form','sm']).to_pylist()
    catalog = {r['key']:r for r in source if r['key'] in allowed}
    parents = defaultdict(set)
    for key,row in catalog.items():
        for raw in row['keys']:
            if within_training_partition(raw,key):
                parents[raw].add(key)
    refs = defaultdict(list)
    with gzip.open(SOURCE,'rb') as reader:
        for line in reader:
            ad = ADDUCT.search(line)
            if ad is None or ad[1].decode() not in WATER:
                continue
            raw = RAW.search(line)[1].decode()
            if len(parents.get(raw,())) != 1:
                continue
            key = next(iter(parents[raw]))
            rec = json.loads(line)
            if not rec['enamine_catalog_id'].startswith('Z'):
                continue
            ev = [float(s) for s in re.findall(r'[0-9.]+',str(rec['collision_energies']))]
            refs[key].append(dict(adduct=rec['adduct'], precursor_mz=float(rec['pepmass']),
                                 ionization_mode='positive' if rec['adduct'].endswith('+') else 'negative', instrument_type=rec['instrument'],
                                 collision_energy_ev=ev, ms2_mzs=[float(v) for v in rec['mzs']],
                                 ms2_normalized_intensities=[float(v) for v in rec['intensities']]))
    groups = defaultdict(list)
    for key,r in catalog.items():
        groups[r['form']].append(key)
    cases = []
    for key,scans in sorted(refs.items()):
        alts = [k for k in groups[catalog[key]['form']] if k != key]
        if not alts: continue
        alts.sort(key=lambda k:hashlib.sha256((key+k).encode()).digest())
        alternatives = [catalog[k]['sm'] for k in alts[:23]]
        cases.append(dict(key=key,formula=catalog[key]['form'], sm=catalog[key]['sm'],alts=alternatives,scans=scans))
    with gzip.open(HERE/'reference.json.gz','wt') as f:json.dump(cases,f,separators=(',',':'))
    save(HERE/'source.json',dict(training_manifest=sha(MANIFEST),measured=sha(REF),july_input=sha(SOURCE),observed=len(refs),
         with_distinct_same_formula_decoy=len(cases),query_decoy_pairs=sum(len(r['alts']) for r in cases),water_scans=sum(len(r['scans']) for r in cases)))
    print('training queries',len(cases),'pairs',sum(len(r['alts']) for r in cases),flush=True)

if __name__=='__main__': main()
