"""Run the frozen measured-neighbor vertex from a masked case table and catalog fingerprints."""
import argparse
from pathlib import Path
from rdkit import RDLogger
from common162 import read,sha,save
from score import apply as all_catalog
from water_route import apply as water_order
from admit import apply as admission
from reference import HERE

def apply(masked,baseline,fp_cache,output):
    selection=HERE/'selection.json'
    for name,h in read(selection)['files_sha256'].items():
        if sha(HERE/name)!=h:raise ValueError('Frozen model component changed: '+name)
    all_catalog(masked,baseline,fp_cache,output,selection)
    water_order(masked,output)
    admission(masked,output)
    files=[p for p in output.glob('*.csv')]+[p for p in output.glob('*.json') if p.name!='applied.json']
    save(output/'applied.json',dict(source=sha(Path(__file__)),outputs={p.name:sha(p) for p in files},
          frozen_parent=sha(selection),protected_admission_policy=sha(HERE/'admission_policy.json')))
if __name__=='__main__':
    RDLogger.DisableLog('rdApp.*')
    p=argparse.ArgumentParser();p.add_argument('--masked',type=Path,required=True);p.add_argument('--baseline',type=Path,required=True)
    p.add_argument('--fp-cache',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    apply(a.masked,a.baseline,a.fp_cache,a.output)
