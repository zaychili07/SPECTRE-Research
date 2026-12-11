"""Decompose false-height and strong-shortfall differences with fixed observed-source labels."""
import argparse,gzip,json
from collections import defaultdict
from pathlib import Path
import numpy as np
import pandas as pd
from proposals import HERE,save,TOL


def main(base):
    import sys
    sys.path.insert(0,str(base/'parent'))
    from metrics173 import measured_assignment
    obs=json.load(gzip.open(HERE/'released_confirmation_intact.json.gz'))
    gold={a['case']:a for a in obs};groups=defaultdict(dict)
    for a in obs:groups[a['molecule_id']][a['program']]=a
    results=json.load(gzip.open(HERE/'public_paired_predictions.json.gz'));ctrl=json.load(gzip.open(HERE/'public_intact_only_predictions.json.gz'))
    omit=set(json.loads((HERE/'released_confirmation_exclusions.json').read_text()))
    records=[]
    def matched(m,queries):
        return np.any(abs(m[:,None]-queries)<=TOL,axis=1) if len(queries) else np.zeros(len(m),bool)
    for r in results:
        sid=r['molecule_id'];case=r['case']
        if sid in omit:continue
        m=np.array(gold[case]['ms2_mzs']);y=np.array(gold[case]['ms2_normalized_intensities']);y/=y.max()
        pm=np.array(r['parent_mz']);old=np.array(r['original_allowed'])
        progs=[v['program'] for v in r['observed_intact_companions']];alts=groups[sid]
        measured=np.concatenate([alts[p]['ms2_mzs'] for p in progs]) if progs else np.array([])
        dos={'conditional':(r['mz'],r['height']),'weighted':ctrl[case]['weighted_intact_only']}
        for arm,(pred,h) in dos.items():
            pred,h=np.array(pred),np.array(h);pi,mi=measured_assignment(pred,h,m,y)
            false=(pi<0);seen=matched(pred,measured);parent=matched(pred,pm)
            categories={'alternate_only':seen&~parent,'parent_only':parent&~seen,'both':parent&seen,'neither':~parent&~seen}
            vals={k+'_false':float(np.sum(h[false&mask])/y.sum()) for k,mask in categories.items()}
            want=(y>=.5)&matched(m,old);height=np.where(mi>=0,h[np.maximum(mi,0)],0.)
            parent_source=matched(m,pm);alt_source=matched(m,measured)
            groups2=dict(alternate_only=alt_source&~parent_source,parent_only=parent_source&~alt_source,
                         both=parent_source&alt_source,neither=~parent_source&~alt_source)
            for k,mask in groups2.items():
                vals[k+'_strong']=float(np.maximum(y-height,0)[want&mask].sum()/want.sum()) if want.any() else None
            records.append(dict(key=sid,arm=arm,**vals))
    df=pd.DataFrame(records);v=df.groupby(['key','arm']).mean().groupby('arm').mean();o={}
    for m in ('false','strong'):
        keys=[k for k in v if k.endswith('_'+m)];o[m]={k:float(v.loc['conditional',k]-v.loc['weighted',k]) for k in keys}
    save(HERE/'public_source_tradeoff.json',o);print(o)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('r174',type=Path);main(p.parse_args().r174.resolve())
