"""Postgrade lower bounds on broad retrieval of previously verified catalog witnesses."""
import csv
import numpy as np
from common162 import read,save,sha
from build import BASE,HERE,SPECS

DEPTHS=(25,100,250,500,1000)
SOURCE=BASE/'spectre166/retrieval/coverage_after.json'


def evaluate(tag, archived):
    known=read(SOURCE)['panels'][archived]['rows']
    subset={}
    for c,row in known.items():
        cids={int(w['cid']) for w in row.get('witnesses',[]) if w['source']=='pubchem' and w['in_query_blocks']}
        if row['native_rank'] is None and cids:subset[c]=cids
    if len(subset)!={'AP':9,'AQ':29}[tag]:raise ValueError('Historical source set changed')
    entries=[]
    for c,witnesses in subset.items():
        with np.load(BASE/'spectre168/wide'/tag/(c+'.npz')) as z:
            ranks={'measured':z['cid'],'measured_only':z['local_cid']}
        with np.load(SPECS[tag][2]/(c+'.npz')) as z:
            ranks.update({m:z[m] for m in ('forward','forward_mass','blend')})
        entry={k:next((r for r,cid in enumerate(seq,1) if int(cid) in witnesses),0) for k,seq in ranks.items()}
        entry['best_any']=min((v for v in entry.values() if v),default=0)
        entries.append(dict(case=c,**entry))
    result={k:{str(d):sum(0<row[k]<=d for row in entries) for d in DEPTHS} for k in entries[0] if k!='case'}
    save(HERE/f'development_depth_{tag}.json',dict(misses=len(entries),source_sha256=sha(SOURCE),counts=result,
        interpretation='Positive matches use previously verified CIDs. Higher-count unions count up to five lists independently truncated at the displayed depth. Other organizer-equivalent CIDs could exist. This does not rerank or alter candidates.'))
    with (HERE/f'development_depth_{tag}.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(entries[0]));w.writeheader();w.writerows(entries)
    print(tag,{m:s['1000'] for m,s in result.items()},flush=True)


if __name__=='__main__':
    evaluate('AP','internal');evaluate('AQ','external_full')
