"""Find repeatable lower-mass product/putative M+2 pairs across energy acquisitions."""
from collections import defaultdict
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent
OFFSETS=[1.9974,1.9674,2.0274]
def signatures(row):
    p=float(row['precursor_mz']);m=np.asarray(row['ms2_mzs']);w=np.asarray(row['ms2_normalized_intensities'])
    valid=np.isfinite(m)&np.isfinite(w)&(w>0)&(m>15)&(m<p-.5)
    m=m[valid];w=w[valid];order=np.argsort(m);m=m[order];w=w[order]
    if not len(w):return [[],[],[]]
    w=w/w.max()
    seeds=np.flatnonzero((m<p-2.6)&(w>=.002));seeds=seeds[np.argsort(-w[seeds],kind='stable')[:48]]
    out=[]
    for offset in OFFSETS:
        matches=[]
        for i in seeds:
            q=m[i]+offset;tol=max(.0018,m[i]*7.e-6);a,b=np.searchsorted(m,[q-tol,q+tol])
            if np.any((w[a:b]/w[i]>=.17)&(w[a:b]/w[i]<=1.45)):matches.append((float(m[i]),float(np.sqrt(w[i]))))
        out.append(matches)
    return out
def collect(rows):
    programs=defaultdict(lambda:defaultdict(list));counts=np.zeros(3,int);eligible=[]
    for row in rows:
        if row['adduct'] not in ('[M+H]+','[M-H2O+H]+'):continue
        ce=tuple(row['collision_energy_ev'] or []);kind=row['adduct'];eligible.append((kind,ce))
        for k,m in enumerate(signatures(row)):
            counts[k]+=len(m)
            for mass,w in m:programs[(kind,k)][ce].append((mass,w))
    recurrence=[[] for _ in range(3)]
    for (kind,k),by in programs.items():
        mass=[(mz,ce,w) for ce,v in by.items() for mz,w in v];mass.sort(key=lambda x:x[0])
        i=0
        while i<len(mass):
            j=i+1
            while j<len(mass) and mass[j][0]-mass[i][0]<=.006:j+=1
            grp=mass[i:j];best={}
            for mz,ce,w in grp:
                if ce not in best or best[ce][1]<w:best[ce]=(mz,w)
            if len(best)>1:recurrence[k].append((kind,float(np.median([v[0] for v in best.values()])),float(np.mean([v[1] for v in best.values()])),len(best)))
            i=j
    return dict(recurring=recurrence,single_scan_observations=counts.tolist(),supported_scans=len(eligible),distinct_adduct_programs=len(set(eligible)))

if __name__=='__main__':
    import argparse,json
    from common162 import cases
    p=argparse.ArgumentParser();p.add_argument('project',type=Path);project=p.parse_args().project
    out={}
    for folder in ('spectre166/panel','spectre166/external/full_panel'):
        out.update({q:collect(rows) for q,rows in cases(project/folder/'masked.parquet').items()})
    (D/'masked_signatures.json').write_text(json.dumps(out,sort_keys=True,indent=2))
