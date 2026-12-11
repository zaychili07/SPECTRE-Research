"""Check the executed submission against the frozen research routes using predictions only."""
import argparse,csv,hashlib,json
from pathlib import Path
import numpy as np
import pyarrow.parquet as pq
from common162 import cases,read_orders,sha,save,write_orders
from vertex import make_query,order,feature_paths,WATER

HERE=Path(__file__).resolve().parent
STUDY=HERE.parent
ROOT=STUDY.parent

def verify(work,test,out,mode):
    run,=list(work.glob('spectre166-*'))
    actual=read_orders(work/'submission.csv')
    baseline=read_orders(run/'r167.csv')
    refbase=read_orders(ROOT/'spectre167/adduct/orders/external/strong.csv')
    mr=read_orders(STUDY/'wide/AQ/admission.csv')
    config=json.loads((STUDY/'ranker/policy.json').read_text())
    with np.load(STUDY/'calibration/model.npz') as z:refw=z['all_examples']
    with np.load(STUDY/'dehydrated/weights.npz') as z:hw,hs=z['coef'],z['scale']
    result={};research={}
    for name,rows in cases(test).items():
        assert baseline[name]==refbase[name]
        wet=any(r['adduct'] in WATER for r in rows)
        layers=[]
        for p in feature_paths('AQ',name):
            with np.load(p) as z:layers.append(dict(z))
        q=make_query(name,wet,*layers,refw,hw,hs)
        expected=mr[name] if wet else q.sm[order(q,np.array(config['weights']),config['other'])].tolist()
        assert actual[name]==expected and len(expected)==25
        research[name]=expected
        result[name]=dict(raw_scans=len(rows),route=config['water' if wet else 'other'],
                          same_rank_as_r167=sum(s==t for s,t in zip(baseline[name],expected)),positions_equal=25)
    with out.with_suffix('.expected.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(['molecule_id','smiles'])
        for case in actual:w.writerow([case,';'.join(research[case])])
    assert (work/'submission.csv').read_bytes()==out.with_suffix('.expected.csv').read_bytes()
    method=('All three exported notebook cells executed in one fresh local Linux process against the real flat parent runtime using only its offline wheelhouse and the R168 attachment.' if mode=='notebook' else 'Raw R166 and R167 notebook cells executed with the original flat runtime and its offline wheels. The corrected third cell ran against those exact parent outputs in a fresh process with matching installed package versions.')
    record=dict(method=method,
                cases=result,scans=sum(len(x) for x in cases(test).values()),fields=pq.read_schema(test).names,
                policy=sha(STUDY/'ranker/policy.json'),notebook=sha(HERE/'SPECTRE_R168_CASMI26.ipynb'),bundle=sha(HERE/'SPECTRE_R168_runtime.zip'),
                raw=sha(test),expected_and_actual_csv=sha(work/'submission.csv'),r167=sha(run/'r167.csv'),
                r166_stages=json.loads((run/'query/receipt.json').read_text()),r168=json.loads((run/'query/r168_receipt.json').read_text()),
                kaggle_hosted_execution=False,submitted=False)
    save(out,record)
    print(record,flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--work',type=Path,required=True);p.add_argument('--test',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--mode',choices=['notebook','components'],default='components')
    a=p.parse_args();verify(a.work,a.test,a.out,a.mode)
