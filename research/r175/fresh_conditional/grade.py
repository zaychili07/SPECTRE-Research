"""Grade the committed arms with the original four screens; one unit per molecule."""
from prepare_test import HERE,R174,read,sha,save
import numpy as np
import pandas as pd
import sys
sys.path.insert(0,str(R174))
from study import summarize,changes,paired
from metrics173 import cell_metrics
def main():
    selection=read(HERE/'selection_lock.json');forecast=read(HERE/'forecast_lock.json')
    assert all(sha(HERE/f)==v for f,v in selection['local'].items())
    assert sha(HERE/'selection_lock.json')==forecast['selection'] and sha(HERE/'predictions.json.gz')==forecast['forecasts']
    obs={r['case']:r for r in read(HERE/'targets.json.gz')};pred=read(HERE/'predictions.json.gz');meta={r['case']:r for r in read(HERE/'selection_manifest.json')}
    rows=[]
    for r in pred:
        k=r['case'];q=obs[k];p=meta[k];m=np.array(q['ms2_mzs']);h=np.array(q['ms2_normalized_intensities'])
        arms=dict(parent=[r['parent_mz'],r['parent_height']],conditional=[r['mz'],r['height']],shuffled=r['shuffled'],direct=r['direct'],weighted_direct=r['weighted_direct'])
        for arm,(pm,ph) in arms.items():
            mt=cell_metrics(np.array(pm),np.array(ph),m,h,np.array(r['original_allowed']))
            rows.append(dict(key=p['key'],program=r['program'],scaffold=p['scaffold'],case=k,stratum=p['stratum'],arm=arm,**mt))
    df=pd.DataFrame(rows);df.to_csv(HERE/'per_case.csv',index=False);out={}
    for label in ['S','E']:
        f=df[df.stratum==label] if len(df) else df
        if not len(f):out[label]=dict(molecules=0,confirmation_eligible=False);continue
        means={k:summarize(g) for k,g in f.groupby('arm')}
        by={k:dict(comparison=changes(means['parent'],means[k]),molecule_paired=paired(f,'parent',k)) for k in means if k!='parent'}
        comparisons={k:dict(comparison=changes(means[k],means['conditional']),molecule_paired=paired(f,k,'conditional')) for k in ['shuffled','direct','weighted_direct']}
        eligible=int(((f.arm=='parent')&(f.n_strong_possible>0)).sum())
        out[label]=dict(molecules=int(f.key.nunique()),scaffolds=int(f.scaffold.nunique()),support_evaluable_molecules=eligible,confirmation_eligible=(label=='S' and eligible>=30),
            means=means,versus_parent=by,conditional_versus_controls=comparisons)
    save(HERE/'result.json',out);print({k:{n:x for n,x in v.items() if n in ('molecules','support_evaluable_molecules')} for k,v in out.items()})
if __name__=='__main__':main()
