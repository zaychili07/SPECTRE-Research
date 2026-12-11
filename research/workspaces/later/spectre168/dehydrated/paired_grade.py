"""Grade only historical development labels. Never open the assessment panel."""
import numpy as np
from rdkit import RDLogger
from common162 import BASE, read, save, sha, read_orders, identity
from grade162 import official
from paired_screen import POLICIES
from hydration import HERE
from export import PANELS

def grade():
    summary={}
    retrieval=read(BASE/'spectre166/retrieval/coverage_after.json')['panels']
    for panel,name in [('AP','internal'),('AQ','external_full')]:
        p=HERE/'paired'/panel;gold=read(PANELS[panel]/'answers.json');locked=read(p/'lock.json')
        stats={};diag={}
        for a in POLICIES:
            path=p/(a+'.csv')
            assert sha(path)==locked['outputs'][a]
            head=read_orders(path);rank={}
            for c,rs in sorted(head.items()):
                g={identity(s) for s in gold[c]['smiles']}
                rank[c]=next((i for i,s in enumerate(rs,1) if identity(s) in g),0)
            mrr=official(list(gold),gold,head);assert abs(mrr-np.mean([1/i if i else 0 for i in rank.values()]))<1e-12
            stats[a]=dict(mrr=mrr,hits=sum(x>0 for x in rank.values()),firsts=sum(x==1 for x in rank.values()),ranks=rank)
        for c,info in retrieval[name]['rows'].items():
            if info['native_rank'] is not None:continue
            witnesses={v['cid'] for v in info['witnesses'] if v['source']=='pubchem' and v['in_query_blocks']}
            with np.load(p/(c+'.npz')) as z:
                if 'parent' not in z:continue
                diag[c]={a:next((i for i,v in enumerate(z[a],1) if v in witnesses),None) for a in ('parent','mean','transfer')}
        top_counts={a:{str(cut):sum(0<(r[a] or 0)<=cut for r in diag.values()) for cut in [25,100,1000]} for a in ('parent','mean','transfer')}
        summary[panel]=dict(stats=stats,water_positive_prior_native_misses=diag,counts=top_counts)
        print(panel,[(a,round(r['mrr'],6),r['hits'],r['firsts']) for a,r in stats.items()],len(diag),top_counts,flush=True)
    save(HERE/'paired/development.json',summary)

if __name__=='__main__':
    RDLogger.DisableLog('rdApp.*');grade()
