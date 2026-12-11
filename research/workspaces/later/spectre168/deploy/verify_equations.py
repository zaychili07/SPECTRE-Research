"""Check the selected-only runtime mathematics on all frozen development prediction rows."""
import csv,io,json,sys
from pathlib import Path
from types import SimpleNamespace
from zipfile import ZipFile
import numpy as np
import pyarrow.parquet as pq

HERE=Path(__file__).resolve().parent
STUDY=HERE.parent
ROOT=STUDY.parent
def orders(p):
    with p.open() as f:return {r['molecule_id']:r['smiles'].split(';') for r in csv.DictReader(f)}
def module(z,path):
    ns={};exec(compile(z.read(path),path,'exec'),ns);return SimpleNamespace(**ns)
def verify():
    with ZipFile(HERE/'SPECTRE_R168_runtime.zip') as z:
        vertex=module(z,'spectre168/deploy/vertex.py')
        chem=module(z,'spectre168/deploy/chemical.py')
        with np.load(io.BytesIO(z.read('spectre168/calibration/model.npz'))) as m:w=m['all_examples']
        settings=json.loads(z.read('spectre168/deploy/selected.json'))
    d={}
    for tag,path in [('AP',ROOT/'spectre166/panel'),('AQ',ROOT/'spectre166/external/full_panel')]:
        expected=orders(STUDY/'ranker/development_outputs'/tag/'oof.csv')
        measured=orders(STUDY/'wide'/tag/'admission.csv');flags={}
        for r in pq.read_table(path/'masked.parquet',columns=['molecule_id','adduct']).to_pylist():
            c=r['molecule_id'];flags[c]=flags.get(c,False) or r['adduct'] in {'[M-H2O+H]+','[M-H2O-H]-','[M-2H2O+H]+'}
        for c,wet in flags.items():
            if wet: seq=measured[c]
            else:
                with np.load(STUDY/'pools/augmented'/tag/(c+'.npz')) as p:
                    prior=np.column_stack([vertex.probability(p[k]) for k in ('head_rank','native_rank','forward_rank','blend_rank','measured_rank','measured_only_rank')])
                    sm=p['sm']
                with np.load(STUDY/'contrast/augmented'/tag/(c+'.npz')) as h:graph=h['x'].astype(float)
                v=chem.design(graph,np.zeros((len(graph),10)),False)@w
                q=SimpleNamespace(sm=sm,prior=prior,signals=v[:,None]);seq=sm[vertex.order(q,None,settings['other'])].tolist()
            if seq!=expected[c]:raise AssertionError('Selected-only runtime differs on '+c)
        d[tag]={'queries':len(flags),'exact_top25_slots':25*len(flags),'measured_route':sum(flags.values()),'reference_route':len(flags)-sum(flags.values())}
    (HERE/'equations.json').write_text(json.dumps(d,indent=2)+'\n');print(d,flush=True)
if __name__=='__main__':verify()
