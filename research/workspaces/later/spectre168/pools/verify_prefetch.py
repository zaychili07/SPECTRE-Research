"""Check both cached supplier-independent stages against previously committed arrays."""
import gzip
import json
from pathlib import Path
import numpy as np
from rdkit import RDLogger
from prefetch import CachedReader
from build import CAT,HERE,ROUTES,SPECS,compact_case
from augment import augment_case
from common162 import read_orders,save,sha


def check(old,actual):
    return set(old.files)==set(actual) and all(np.array_equal(old[k],actual[k]) for k in old.files)


def verify():
    RDLogger.DisableLog('rdApp.*')
    work,head,coarse=SPECS['AP']
    q='AP001';name=q+'.npz'
    w=HERE.parent/'wide/AP'/name
    with gzip.open(work/'index/fronts.json.gz','rt') as f:fronts=json.load(f)
    src=coarse/name
    with np.load(src) as z:base=dict(z)
    core=compact_case(read_orders(head)[q],fronts[q],base,CachedReader(CAT,[src],ROUTES))
    with np.load(HERE/'AP'/name) as z:assert check(z,core)
    with np.load(w) as z:lanes=[z[k] for k in ('cid','local_cid')]
    aug=augment_case(core,lanes,base,fronts[q],CachedReader(CAT,[w],('cid','local_cid')))
    with np.load(HERE/'augmented/AP'/name) as z:assert check(z,aug)
    save(HERE/'prefetch_verification.json',dict(case=q,core_and_augmented_all_columns_equal=True,driver_sha256=sha(HERE/'prefetch.py'),core_sha256=sha(HERE/'AP'/name),augmented_sha256=sha(HERE/'augmented/AP'/name)))


if __name__=='__main__':verify()
