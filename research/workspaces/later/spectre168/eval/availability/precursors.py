"""Emit only precursor masses/adducts for speculative caching of independently admitted PubChem rows."""
from pathlib import Path
import gzip,json,hashlib
import pyarrow as pa,pyarrow.parquet as pq
from common162 import read,save,sha
P=Path(__file__).resolve().parent
def main():
    w=P/'strict'
    data=json.load(gzip.open(w/'staged.json.gz'));bad=set(read(P/'reannotation.json')['excluded'])
    columns=['precursor_mz','adduct','ionization_mode','molecule_id'];rows=[]
    groups=sorted(set(data)-bad,key=lambda s:hashlib.sha256(('R168-speculative-mass-cache:'+s).encode()).digest())
    for i,k in enumerate(groups,1):
        for rs in data[k]:rows.append({**{c:rs['scan'][c] for c in columns[:-1]},'molecule_id':f'P{i:03d}'})
    path=w/'precursor_only.parquet'
    pq.write_table(pa.Table.from_pylist(rows),path,compression='zstd')
    save(w/'precursor_only_receipt.json',dict(columns=columns,opaque_groups=len(groups),rows=len(rows),sha256=sha(path),purpose='Unlabeled mass-window fingerprint warmup on a pre-exclusion superset. No fragment arrays, source metadata or identities are available. Final masked inputs must be verified against the finished source audits.'))
    print(len(groups),len(rows),sha(path))
if __name__=='__main__':main()
