"""Reconstruct each 257-candidate order and challenge margin from masked spectral weights and graph support."""
from pathlib import Path
from collections import Counter
import csv,gzip,io,json
import numpy as np
HERE=Path(__file__).resolve().parent
TIE=1e-7


def metrics(v,truth,rival):
    target=v[truth];above=int(sum(v>target+TIE));tied=int(sum(abs(v-target)<=TIE))
    if not tied:raise ValueError('No target')
    diff=float(target-v[rival])
    return dict(mrr25=float(np.sum(1/np.arange(above+1,min(above+tied,25)+1))/tied),
        first=float(1/tied if above==0 else 0),top3=float(max(0,min(3-above,tied))/tied),
        win=float(1 if diff>TIE else 0 if diff<-TIE else .5),best=above+1,worst=above+tied)


def main():
    index=json.loads((HERE/'index.json').read_text());arms=index['arms'];donors=index['donors']
    results=[];g=[];ind={};replayed=Counter()
    by={a:{k:[] for k in ['mrr25','first','top3','win']} for a in arms}
    nscan=Counter();npeak=Counter();read_counts={a:[] for a in arms}
    for key,d in sorted(donors.items()):
        g.append(d['scaffold']);f=np.load(HERE/'data'/(key+'.npz'))
        score=(f['matrix'].astype('f8')@f['weights']).astype('f4')
        for j,a in enumerate(arms):
            v=metrics(score[:,j],d['truth'],d['hard_rival'])
            if a in d['native']:
                expected=d['native'][a]
                if [v['best'],v['worst']]!=expected['tied_rank'] or v['win']!=expected['win']:
                    raise ValueError(f"Native mismatch: {key} {a} {[v['best'],v['worst']]} vs {expected}")
                replayed[a]+=1
            for k in by[a]:by[a][k].append(v[k])
            nscan[a]+=d['scans'][j];npeak[a]+=d['read_peaks'][j]
            results.append(dict(key=key,arm=a,**v,scans=d['scans'][j],peaks=d['read_peaks'][j]))
    rng=np.random.default_rng(175)
    groups,idx=np.unique(g,return_inverse=True);ng=len(groups)
    cluster=rng.integers(0,ng,(8000,ng));sizes=np.bincount(idx);den=sizes[cluster].sum(axis=1)
    donor=rng.integers(0,len(g),(8000,len(g)))
    summaries={a:{k:float(np.mean(v)) for k,v in m.items()}|dict(scans=nscan[a],structural_peak_observations=npeak[a]) for a,m in by.items()}
    comparisons={}
    pivots=[('R171_offline','R171'),('R174_ordinary_adapter','R174'),('R174','R171_offline'),('R174','R171'),('R174_read40','R174'),('confirmed_emitted','R174'),
            ('true_heights','confirmed_emitted'),('true_centers','true_heights'),('expanded_roster','true_centers'),
            ('measured','expanded_roster'),('expanded_roster','parent_roster'),('measured','R174'),
            ('measured_read40','measured'),('measured_flat','measured'),('measured_shuffled','measured')]
    for a,b in pivots:
        k=a+' vs '+b;comparisons[k]={}
        for col in ['mrr25','win']:
            v=np.array(by[a][col])-by[b][col];sc=np.bincount(idx,weights=v)
            comparisons[k][col]=dict(gain=float(v.mean()),donor_ci95=np.quantile(v[donor].mean(1),[.025,.975]).tolist(),
                scaffold_ci95=np.quantile(sc[cluster].sum(1)/den,[.025,.975]).tolist(),better=int(sum(v>1e-12)),worse=int(sum(v< -1e-12)))
    out=dict(donors=len(donors),scaffolds=ng,truth_inserted=sum(x['inserted'] for x in donors.values()),
        frozen_ranks_and_rivals_verified=dict(replayed),metrics=summaries,contrasts=comparisons)
    (HERE/'result.json').write_text(json.dumps(out,indent=2))
    with gzip.GzipFile(str(HERE/'donor_results.csv.gz'),'wb',mtime=0) as binary, io.TextIOWrapper(binary) as f:
        wr=csv.DictWriter(f,fieldnames=list(results[0]));wr.writeheader();wr.writerows(results)
    print('verified native controls',dict(replayed));print([(a,round(s['mrr25'],4),round(s['win'],4)) for a,s in summaries.items()])


if __name__=='__main__':main()
