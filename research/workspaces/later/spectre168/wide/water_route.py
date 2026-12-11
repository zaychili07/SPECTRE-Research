"""Select the water-loss conditional model on AP/AQ and apply it to masked panels."""
import argparse
from pathlib import Path
from functools import lru_cache
import numpy as np
from common162 import cases,read,read_orders,write_orders,save,sha,official_metric
from grade162 import official
from score import CONFIGS,SPLITS
from reference import HERE
WATER={'[M-H2O+H]+','[M-H2O-H]-','[M-2H2O+H]+'}

def activate(masked):
    return {c:any(row.get('adduct') in WATER for row in rows) for c,rows in cases(masked).items()}

def routed(masked,arms,arm):
    water=activate(masked);base=read_orders(arms/'baseline.csv');h=read_orders(arms/(arm+'.csv'))
    if set(water)!=set(base) or set(water)!=set(h):raise ValueError('Incomplete policies')
    return {c:(h[c] if w else base[c]) for c,w in water.items()}

def lock():
    dev=read(HERE/'development.json'); results={}
    for name in ('AP','AQ'):
        p=SPLITS[name][0];flag=activate(p/'masked.parquet');s=dev[name];gold=read(p/'answers.json')
        mask=np.array([flag[c] for c in s['case_order']]);baseline=np.array(s['ranks']['baseline'])
        arms={}
        for arm in CONFIGS:
            rank=np.where(mask,s['ranks'][arm],baseline);rr=[1/r if r else 0. for r in rank]
            mrr=official(s['case_order'],gold,routed(p/'masked.parquet',HERE/name,arm))
            if abs(mrr-np.mean(rr))>1.e-12:raise ValueError('Official rank mismatch')
            arms[arm]=dict(mrr=mrr,first=int((rank==1).sum()),hits=int((rank>0).sum()),
                new_hits=[c for c,r,b in zip(s['case_order'],rank,baseline) if r and not b],
                lost_hits=[c for c,r,b in zip(s['case_order'],rank,baseline) if b and not r],
                lost_firsts=[c for c,r,b in zip(s['case_order'],rank,baseline) if b==1 and r!=1])
        results[name]=arms
    def criterion(arm):
        rows=[r[arm] for r in results.values()]
        delta=[r[arm]['mrr']-r['baseline']['mrr'] for r in results.values()]
        return (min(delta)>=0 and not any(x['lost_firsts'] or x['lost_hits'] for x in rows),
                min(delta),sum(delta),-list(CONFIGS).index(arm))
    selected=max(CONFIGS,key=criterion)
    data=dict(route='Only when a registered water-loss adduct is present, rerank using the chosen broad evidence. Other queries retain their exact R167 order.',
        selected=selected,earlier_arm_lock=sha(HERE/'selection.json'),source_commit=sha(Path(__file__)),
        setting='A secondary decision after AP/AQ diagnostics, prior to grading AR or any AS predictions.',
        development=results)
    save(HERE/'water_policy.json',data)
    for n in ('AP','AQ'):
        out=HERE/n/'water_selected.csv';write_orders(out,routed(SPLITS[n][0]/'masked.parquet',HERE/n,selected))
    print(selected,sha(HERE/'water_policy.json'),flush=True)
def apply(masked,arms):
    p=HERE/'water_policy.json';policy=read(p)
    if sha(Path(__file__))!=policy['source_commit'] or sha(HERE/'selection.json')!=policy['earlier_arm_lock']:
        raise ValueError('Policy or code differs from freeze')
    h=routed(masked,arms,policy['selected']);out=arms/'water_selected.csv';write_orders(out,h)
    save(arms/'water_lock.json',dict(masked=sha(masked),raw=sha(arms/'receipt.json'),policy=sha(p),predictions=sha(out)))
    print(out,sha(out),flush=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=['lock','apply'])
    parser.add_argument('--masked',type=Path);parser.add_argument('--arm-dir',type=Path)
    args=parser.parse_args()
    if args.mode=='lock':
        for f in ('canonicalize_smiles_to_ik14','heavy_atom_composition'):
            setattr(official_metric,f,lru_cache(90000)(getattr(official_metric,f)))
        lock()
    else:apply(args.masked,args.arm_dir)
