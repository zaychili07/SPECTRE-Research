"""Quantify where reachable development targets fall below the frozen decision boundary."""
import numpy as np
from common162 import read,save,sha
from rank import load_panel,SPECS,HERE
from attribution import load,weights


def diagnostic():
    basic={t:load(t) for t in ('AP','AQ')}
    records={t:load_panel(t,SPECS[t][0],True) for t in basic}
    out={}
    for train,test in [('AQ','AP'),('AP','AQ')]:
        w=weights(basic[train][0],basic[test][1],list(range(10)))
        groups={}
        for rec in records[test].values():
            valid=np.flatnonzero(rec['target'])
            if not len(valid):continue
            scores=rec['prior']+rec['x']@w;order=np.argsort(-scores,kind='stable');where=np.flatnonzero(rec['target'][order]);i=int(order[where[0]]);rank=int(where[0])+1
            group='outside_280' if not np.any(rec['aug'][valid]) else 'in_first_25' if np.any(valid<25) else 'in_280_only'
            if rank<=25:continue
            cutoff=order[24];gap=rec['prior'][cutoff]-rec['prior'][i]
            difference=(rec['x'][cutoff]-rec['x'][i])*w
            groups.setdefault(group,[]).append(dict(rank=rank,rank_prior_gap=gap,source_formula_gap=difference[:3].sum(),fragment_formula_gap=difference[3:8].sum(),other_gap=difference[8:].sum(),total_gap=scores[cutoff]-scores[i]))
        out[test]={}
        for k,entries in groups.items():
            d={j:float(np.median([r[j] for r in entries])) for j in entries[0]}
            out[test][k]=dict(n=len(entries),median=d,best=int(min(i['rank'] for i in entries)),worst=int(max(i['rank'] for i in entries)))
    save(HERE/'development_failure.json',dict(policy_sha256=sha(HERE/'policy.json'),code_sha256=sha(__file__),semantics='Each reachable correct molecule missed under cross-panel fits compared with its query rank-25 cutoff. Positive terms favor the cutoff. Medians of component differences need not sum.',panels=out))


if __name__=='__main__':diagnostic()
