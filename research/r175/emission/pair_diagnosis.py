"""Show why a one-pair correction captures so little of the one-pair measured potential."""
import json
import joblib
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits
from emission import ROOT,records,get_lock,parents,encode,predict,write
from swap import swaps
from metrics173 import cell_metrics


def main():
    sel=json.loads((ROOT/'swap_lock.json').read_text())['chosen'];_,cut,agree=sel.split('_')
    p,g,h=get_lock();bs=parents();model=joblib.load(ROOT/'emission_heads.joblib');result={}
    for tag,rows in records().items():
        cs=encode(rows,bs,g,h,p);predict(cs,model);data=[]
        for r,c in zip(rows,cs,strict=True):
            m,heights,inc,cor,oracle=swaps(c,r,model[1])
            ix=np.triu_indices(len(m),1);gains=inc[ix];actual=oracle[ix]
            pred=np.where(cor[ix],gains,-np.inf) if agree=='True' else gains
            if not np.any(np.isfinite(pred)):continue
            choose=pred.argmax();ideal=actual.argmax()
            a,b=ix[0][choose],ix[1][choose];ai,bi=ix[0][ideal],ix[1][ideal]
            if actual[ideal]<=0:continue
            used=pred[choose]>float(cut)
            rank=1+np.count_nonzero(pred>pred[ideal]) if np.isfinite(pred[ideal]) else None
            data.append(dict(key=r['key'],program=r['program'],swapped=bool(used),
                selected_relative_sq_error_gain=float(actual[choose]) if used else 0.,
                available_relative_sq_error_gain=float(actual[ideal]),
                selected_apex=bool(used and max(heights[a],heights[b])==1.),
                oracle_apex=bool(max(heights[ai],heights[bi])==1.),
                selected_height_difference=abs(heights[a]-heights[b]) if used else 0.,
                oracle_height_difference=abs(heights[ai]-heights[bi]),
                oracle_allowed_by_corroboration=bool(cor[ix][ideal]),oracle_pair_rank_in_learned_options=rank,
                same_pair=bool(choose==ideal and used)))
        f=pd.DataFrame(data)
        d=f.selected_relative_sq_error_gain.to_numpy()
        result[tag]=dict(cells_with_positive_measured_opportunity=len(f),chosen_pair_improves=int((d>1.e-12).sum()),
            chosen_pair_harms=int((d< -1.e-12).sum()),chosen_pair_tied=int((abs(d)<=1.e-12).sum()),
            exact_oracle_pair=int(f.same_pair.sum()),oracle_pair_allowed_by_corroboration=int(f.oracle_allowed_by_corroboration.sum()),
            oracle_pair_top10_of_eligible=int((f.oracle_pair_rank_in_learned_options<=10).sum()),
            oracle_pair_median_rank_eligible=float(f.oracle_pair_rank_in_learned_options.median()),
            median_height_exchange_learned=float(f.selected_height_difference.median()),
            median_height_exchange_oracle=float(f.oracle_height_difference.median()),
            selected_apex=int(f.selected_apex.sum()),oracle_apex=int(f.oracle_apex.sum()))
        f.to_csv(ROOT/(tag+'_pair_diagnosis.csv.gz'),index=False,compression={'method':'gzip','mtime':0})
        print(tag,result[tag],flush=True)
    write('pair_diagnosis.json',result)
if __name__=='__main__':
    with threadpool_limits(1):main()
