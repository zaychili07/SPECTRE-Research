"""Select one fixed recipe on AP/AQ only. Reopened AR grading is handled separately."""
from functools import lru_cache
from pathlib import Path

import numpy as np
from rdkit import RDLogger
from common162 import read, read_orders, save, sha, official_metric
from grade162 import correct, official
from reference import BASE,HERE
from score import CONFIGS,SPLITS

DEV={'AP':'internal','AQ':'external_full'}

def grade_panel(name, inventory):
    path,_=SPLITS[name];gold=read(path/'answers.json')
    cases=sorted(gold);result={};arrays={}
    for arm in CONFIGS:
        ranked=read_orders(HERE/name/(arm+'.csv'))
        ranks=np.array([next((i for i,s in enumerate(ranked[c],1) if correct(gold[c],s)),0) for c in cases])
        rr=np.divide(1,ranks,out=np.zeros(len(cases)),where=ranks>0)
        if abs(np.mean(rr)-official(cases,gold,ranked))>1e-12:raise ValueError('Organizer score mismatch')
        if arm=='baseline':base=ranks.copy();old=rr.copy()
        result[arm]=dict(n=len(ranks),mrr=float(rr.mean()),delta=float((rr-old).mean()),hits=int(np.count_nonzero(ranks)),first=int((ranks==1).sum()),
            lost=[c for c,a,b in zip(cases,base,ranks) if a and not b],added=[c for c,a,b in zip(cases,base,ranks) if not a and b],
            lost_first=[c for c,a,b in zip(cases,base,ranks) if a==1 and b!=1],
            gained_first=[c for c,a,b in zip(cases,base,ranks) if b==1 and a!=1])
        arrays[arm]=ranks.tolist()
    stages={}
    for c,row in inventory['panels'][DEV[name]]['rows'].items():
        cids={x['cid'] for x in row.get('witnesses',[]) if x['source']=='pubchem' and x.get('in_query_blocks')}
        if not cids:continue
        with np.load(HERE/name/(c+'.npz')) as z:
            def rank(arm):
                ix=np.flatnonzero(np.isin(z[arm],list(cids)))
                return int(ix[0]+1) if len(ix) else 0
            stages[c]={'local':rank('local_cid'),'combined':rank('cid')}
    funnel={a:{str(n):sum(0<r[a]<=n for r in stages.values()) for n in (25,100,1000)} for a in ('local','combined')}
    return dict(arms=result,ranks=arrays,case_order=cases,previous_misses=len(stages),certified_cid_recall=funnel,witness_ranks=stages)

def main():
    RDLogger.DisableLog('rdApp.*')
    for f in ('canonicalize_smiles_to_ik14','heavy_atom_composition'):
        setattr(official_metric,f,lru_cache(90000)(getattr(official_metric,f)))
    inventory=read(BASE/'spectre166/retrieval/coverage_after.json')
    results={k:grade_panel(k,inventory) for k in DEV}
    for k,s in results.items():
        print(k,[(a,round(r['mrr'],6),r['hits'],r['first']) for a,r in s['arms'].items()],s['certified_cid_recall'],flush=True)
    save(HERE/'development.json',results)
    def quality(arm):
        r=[results[k]['arms'][arm] for k in DEV];delta=[v['delta'] for v in r]
        return (min(delta)>=0 and not any(v['lost_first'] for v in r),
                min(delta),sum(delta),-list(CONFIGS).index(arm))
    best=max((a for a in CONFIGS if a!='baseline'),key=quality)
    save(HERE/'selection.json',dict(selected=best,development_supported=bool(quality(best)[0] and quality(best)[2]>0),
         policy='Challenge ordering is the best guarded (nonnegative gain on each panel and no lost firsts) arm, otherwise highest worse-panel change, then summed change, then earlier fixed arm. Incumbent remains deployable if unsupported.',
         development_only=DEV,development_sha256=sha(HERE/'development.json'),files_sha256={s:sha(HERE/s) for s in ['protocol.json','reference.py','reference.json','bank.npz','score.py','neighbor.py','near.cpp','near.so','choose.py']},
         development_receipts={k:sha(HERE/k/'receipt.json') for k in DEV}))
    print('Locked',best,sha(HERE/'selection.json'),flush=True)
if __name__=='__main__':main()
