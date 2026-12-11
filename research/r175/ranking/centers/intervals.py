"""Cluster uncertainty for mass error and paired molecular rank change."""
import argparse,json,gzip
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent


def main(package):
    cells=json.load(gzip.open(HERE/'cells.json.gz'))
    tr=json.load(gzip.open(package/'inputs/train.json.gz'));dev=json.load(gzip.open(package/'inputs/dev.json.gz'));hist=json.load(gzip.open(package/'inputs/historical.json.gz'))
    lookup={d['key']:d['scaffold'] for d in [*tr,*dev,*hist]};rng=np.random.default_rng(17511);out={}
    for tag,rows in cells.items():
        counts={}
        for v in rows:
            k=lookup[v['key']];counts.setdefault(k,np.zeros(3));counts[k]+=np.array([v['original_matches'],
                      v['inside_new']-v['inside_original'],v['absolute_error_after_mDa']-v['absolute_error_before_mDa']])
        m=np.array(list(counts.values()));ids=rng.integers(len(m),size=(10000,len(m)))
        b=m[ids].sum(1);total=m.sum(0)
        out[tag]={k:dict(delta=float(total[j]/total[0]),scaffold_ci95=np.quantile(b[:,j]/b[:,0],[.025,.975]).tolist()) for j,k in [(1,'tight_rate'),(2,'mean_abs_error_mDa')]}
    ranks=json.loads((HERE/'ordinary_rank.json').read_text())['ranks'];rr=lambda x:1/x if 0<x<=25 else 0
    for tag in ('AP','AQ'):
        rows={q:r for q,r in ranks.items() if q.startswith(tag)};out[tag]={}
        for arm in ('parent','R174'):
            diffs={q:rr(r['corrected'])-rr(r[arm]) for q,r in rows.items()};v=np.array(list(diffs.values()))
            boot=v[rng.integers(len(v),size=(10000,len(v)))].mean(1)
            out[tag][arm]=dict(mean_delta=float(v.mean()),query_ci95=np.quantile(boot,[.025,.975]).tolist(),
                higher_rr=int(sum(v>0)),lower_rr=int(sum(v<0)),affected={q:[rows[q][arm],rows[q]['corrected']] for q,d in diffs.items() if d})
    (HERE/'intervals.json').write_text(json.dumps(out,indent=2));print(json.dumps(out['AQ']['parent']))


if __name__=='__main__':
    import sys
    main(Path(sys.argv[1]))
