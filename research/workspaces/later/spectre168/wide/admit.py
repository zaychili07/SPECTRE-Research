"""Apply one fixed admission rule discovered on development, before AR or new outcomes."""
from pathlib import Path
import argparse
import numpy as np
from common162 import read,read_orders,write_orders,save,sha,identity
from water_route import activate
from reference import HERE

def apply(masked,arms):
    policy=HERE/'admission_policy.json';rules=read(policy)
    if sha(__file__)!=rules['source_sha256']:raise ValueError('Changed admission policy')
    observable=activate(masked)
    base=read_orders(arms/'baseline.csv');head=read_orders(arms/'head035.csv');suggest=read_orders(arms/'select070.csv')
    out={}
    for c,h in base.items():
        if not observable[c]:
            out[c]=h
            continue
        known={identity(s) for s in h}
        entering={i:s for i,s in enumerate(suggest[c]) if identity(s) not in known}
        if len(entering)>3:raise ValueError('Underlying causal slate has changed')
        keep={identity(s) for s in h[:25-len(entering)]}
        survivors=iter(s for s in head[c] if identity(s) in keep)
        out[c]=[entering[i] if i in entering else next(survivors) for i in range(25)]
        if len(set(map(identity,out[c])))!=25:raise ValueError('Duplicate chemical identity')
    dest=arms/'admission.csv';write_orders(dest,out)
    save(arms/'admission_lock.json',dict(policy_sha256=sha(policy),mask=sha(masked),source_order_sha256=sha(arms/'receipt.json'),output=sha(dest)))
    return out
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--masked',type=Path,required=True);p.add_argument('--arm-dir',type=Path,required=True)
    a=p.parse_args();apply(a.masked,a.arm_dir)
