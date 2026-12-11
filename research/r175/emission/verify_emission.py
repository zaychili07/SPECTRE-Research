"""Reconstruct the clean-panel forecasts and verify the one-exchange and target-informed gates."""
import json
import joblib
import numpy as np
from threadpoolctl import threadpool_limits
from oracle import ROOT,records,stats,report,write
from emission import get_lock,parents,encode,predict,grade,sha
from swap import grades

def compare(actual,expected):
    for k,v in expected.items():
        if isinstance(v,dict):compare(actual[k],v)
        elif isinstance(v,(float,int,bool)):np.testing.assert_allclose(actual[k],v,rtol=0,atol=1e-10)
        elif isinstance(v,list):np.testing.assert_allclose(actual[k],v,rtol=0,atol=1e-10)
        else:assert actual[k]==v

def main():
    p,g,h=get_lock();bs=parents();rows=records()['clean']
    lock=json.loads((ROOT/'lock.json').read_text());swlock=json.loads((ROOT/'swap_lock.json').read_text())
    path=ROOT/'emission_heads.joblib';assert sha(path)==lock['model_sha']==swlock['model_sha256']
    assert sha(ROOT/'emission.py')==lock['code_sha'];assert sha(ROOT/'swap.py')==swlock['code_sha256']
    weights=joblib.load(path)
    cs=encode(rows,bs,g,h,p);predict(cs,weights)
    saved=json.loads((ROOT/'emission_results.json').read_text())['clean']
    for name in ('full','even'):
        oracle,_,_=grade(rows,cs,weights[1],name,lock['selected']['anchor'],lock['selected']['fixed'])
        compare(oracle,{k:v for k,v in saved[name].items() if k!='comparison'})
    si=swlock['chosen'];_,threshold,corroboration=si.split('_')
    s=grades(rows,cs,weights[1],{'R171':('none',0,False),'one_exchange_oracle':('oracle',0,False),
        si:('learned',float(threshold),corroboration=='True')})
    compare(s,json.loads((ROOT/'swap.json').read_text())['clean'])
    reportdata=json.loads((ROOT/'oracle.json').read_text())['clean']
    for name in ('R171','R174','oracle_fixed_emitted','oracle_roster'):
        f,cells=stats(rows,cs,p,name)
        compare(report(f),{k:v for k,v in reportdata[name].items() if k in ('metrics','counts')})
    cv=json.loads((ROOT/'coverage.json').read_text())['clean'];cl=json.loads((ROOT/'coverage_lock.json').read_text())
    assert sha(ROOT/'coverage.py')==cl['code_sha256']
    for arm,score in [('full','new'),('even','even')]:
        selected,_,_=grade(rows,cs,weights[1],arm,cl['chosen']['anchor'],False)
        compare(selected,cv[score])
    receipt=dict(coverage_and_control_reproduced=True,clean_molecules=len({r['key'] for r in rows}),clean_scans=len(rows),full_and_even_match=True,
        four_roster_oracle_and_parent_arms_match=True,single_exchange_oracle_and_predictor_match=True)
    write('verification.json',receipt);print(receipt)
if __name__=='__main__':
    with threadpool_limits(1):main()
