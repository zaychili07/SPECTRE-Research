import argparse,gzip,json,sys
from pathlib import Path
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits
from energy import HERE,point,weights,vector,write

def main():
    a=argparse.ArgumentParser();a.add_argument('r174',type=Path);args=a.parse_args()
    sys.path[:0]=[str(args.r174.resolve()),str(args.r174.resolve()/'parent')]
    from translate171 import Translator,safe_peaks
    from metrics173 import cell_metrics
    base=Translator.load(args.r174/'parent/model.joblib');rows=json.load(gzip.open(HERE/'public_np_pairs.json.gz'))
    records=[]
    for row in rows:
        w,d=row['wet'],row['dry']
        if d is None or weights(vector(w)) is None:continue
        prec=w['precursor_mz'];m,h=safe_peaks(w['ms2_mzs'],w['ms2_normalized_intensities'],prec)
        dm,dh=safe_peaks(d['ms2_mzs'],d['ms2_normalized_intensities'],d['precursor_mz'])
        if min(len(m),len(dm))<2:continue
        (pm,ph),roster=point(base,w,safe_peaks)
        native='20|40|60' if len(vector(w))>1 else str(int(min((20,40,60),key=lambda v:abs(v-vector(w)[0]))))
        for arm,(mz,height) in [('acquisition_type_control',base.translation(m,h,prec,native,'learned')),
                                ('bridge',(pm,ph))]:
            records.append(dict(key=row['key'],energy=str(vector(w)),arm=arm,**cell_metrics(mz,height,dm,dh,roster)))
    v=pd.DataFrame(records);v.to_csv(HERE/'step_comparator_cells.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    fields=['strong_shortfall','nsse','false_intensity','cosine']
    def summarize(f):
        g=f.groupby(['key','arm'])[fields].mean()
        delta=g.xs('bridge',level=1)-g.xs('acquisition_type_control',level=1);ci={}
        for c in fields:
            x=delta[c].dropna().to_numpy()
            ii=np.random.default_rng(175).integers(len(x),size=(6000,len(x)))
            ci[c]=dict(n=len(x),delta=float(x.mean()),ci95=np.quantile(x[ii].mean(1),[.025,.975]).tolist())
        return dict(means=g.groupby('arm').mean().T.to_dict(),paired=ci)
    res={'all':summarize(v),'by_program':{k:summarize(g) for k,g in v.groupby('energy')}}
    write('step_comparator.json',res);print(res['all'])

if __name__=='__main__':
    with threadpool_limits(1):main()
