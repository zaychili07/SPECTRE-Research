"""Register one R168 primary before the new external outcomes are examined."""
import argparse
import json
from pathlib import Path
from judge import BASE,HERE,commit
from common162 import sha,read

def register(method,arm,files):
    if not files:raise ValueError('A decision must identify a frozen policy or implementation')
    target=HERE/'primary_registration.json'
    if not target.exists() and any((HERE/folder/tag/'scorecard.json').is_file()
                                   for folder in ('results','secondary','control') for tag in ('AS','AT')):
        raise RuntimeError('New external outcomes already released')
    entries={}
    for file in files:
        p=file.absolute()
        if not p.is_file() or not p.is_relative_to(BASE):raise ValueError(f'Invalid policy dependency {p}')
        entries[str(p.relative_to(BASE))]=sha(p)
    data=dict(method=method,arm=arm,primary_panel='AS',supplementary_panel='AT',exposed_transfer_panel='AR',
              selection='Named before evaluating the new external panel; complete predictions must be independently sealed.',
              cohort_protocol_sha256=sha(HERE/'availability/protocol.json'),baseline_anchor_sha256=sha(HERE/'R167_frozen_limits.json'),
              metric='Organizer MRR@25 across distinct molecules in the preselected primary cohort, including every miss.',
              threshold=0.5,unpooled=True,policy_sha256=entries)
    commit(target,data,True)
    print(target,sha(target),flush=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--method',required=True);parser.add_argument('--arm',default='r168')
    parser.add_argument('files',nargs='+',type=Path);arg=parser.parse_args();register(arg.method,arg.arm,arg.files)
