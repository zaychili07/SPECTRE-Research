"""Evaluate AP/AQ development arms only. The AR endpoint is handled by the separate central grader."""
import argparse
import numpy as np
from rdkit import RDLogger
from common162 import BASE,identity,read,read_orders,save,sha
from grade162 import official
from hydration import HERE
from ranking import PROTOCOLS

def grade(augmented):
    paths={'AP':BASE/'spectre166/panel','AQ':BASE/'spectre166/external/full_panel'}
    root=HERE/'orders';results={}
    if augmented:root=root/'augmented'
    for panel,folder in paths.items():
        out=root/panel
        lock=read(out/'lock.json');gold=read(folder/'answers.json');ids=sorted(gold);stats={}
        active={}
        for c in ids:
            f=HERE/'features'/('augmented' if augmented else '')/panel/(c+'.npz')
            with np.load(f) as z:active[c]=z['x'].any()
        for a in PROTOCOLS:
            p=out/(a+'.csv');assert sha(p)==lock['rankings'][a];orders=read_orders(p)
            ranks={}
            for c in ids:
                keys={identity(s) for s in gold[c]['smiles']}
                ranks[c]=next((i for i,s in enumerate(orders[c],1) if identity(s) in keys),0)
            rr=lambda r:1/r if r else 0
            overall=float(np.mean([rr(ranks[c]) for c in ids]));assert abs(official(ids,gold,orders)-overall)<1e-12
            sub=[c for c in ids if active[c]]
            stats[a]=dict(mrr=overall,water_mrr=float(np.mean([rr(ranks[c]) for c in sub])) if sub else None,
                          hits=sum(r>0 for r in ranks.values()),firsts=sum(r==1 for r in ranks.values()),ranks=ranks)
        results[panel]=stats
    save(root/'development.json',results)
    for c,v in results.items():print(c,[(a,round(r['mrr'],6),r['hits'],r['firsts']) for a,r in v.items()])
if __name__=='__main__':
    RDLogger.DisableLog('rdApp.*');p=argparse.ArgumentParser();p.add_argument('--augmented',action='store_true');grade(p.parse_args().augmented)
