"""Compare every eligible pair through the two original adapters and the parity correction."""
import argparse,csv,gzip,json,sys
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
import pandas as pd
from parity import singleton
HERE=Path(__file__).resolve().parent


def main(package):
    sys.path.insert(0,str(package))
    from study import parents,load_rows,components,output,get_lock,metrics,summarize,changes,paired
    from translate171 import safe_peaks,consensus
    b=parents();policy,gaps,heads=get_lock();roll={};stats={};records=[]
    for split in ['historical','clean_dev']:
        rows=load_rows('historical' if split=='historical' else 'dev')
        if split=='clean_dev':rows=[r for r in rows if r['key']!='HVKAFWVJCVJLRM']
        choices={'frozen_pair':rows,'ordinary_adapter':[],'consensus64':[]}
        cn=Counter();mx=[]
        for r in rows:
            m,w=r['raw_wet'][0];m,w=np.array(m),np.array(w);prec=r['wet_prec']
            mass,h=safe_peaks(m,w,prec);mm,hh=singleton(m,w,prec)
            matched=len(mm)==len(r['wm']) and np.allclose(mm,r['wm'],rtol=0,atol=1e-4) and np.allclose(hh,r['ww'],rtol=0,atol=1e-5)
            raw_match=len(mass)==len(r['wm']) and np.allclose(mass,r['wm'],rtol=0,atol=1e-4) and np.allclose(h,r['ww'],rtol=0,atol=1e-5)
            cn.update(dict(cells=1,raw_matches_frozen=int(raw_match),new_consensus_matches_frozen=int(matched),
                cells_with_true_merges=int(len(mass)>len(mm)),mass_vertices_merged=len(mass)-len(mm)))
            if len(mass)==len(mm):mx.append(float(np.max(abs(mass-mm))))
            choices['ordinary_adapter'].append(dict(r,wm=mass,ww=h))
            choices['consensus64'].append(dict(r,wm=mm,ww=hh))
        stats[split]=dict(cn,singleton_mass_change_without_merges_max=max(mx,default=0.))
        baseline=components(rows,b,gaps,heads)
        for label,rr in choices.items():
            cells=baseline if label=='frozen_pair' else components(rr,b,gaps,heads)
            for arm,rule in [('R171',None),('R174',policy)]:
                for r,c,orig in zip(rows,cells,baseline,strict=True):
                    m,h=output(c,r['wet_prec'],rule)
                    val=metrics(r,orig,m,h)
                    records.append(dict(split=split,adapter=label,model=arm,key=r['key'],program=r['program'],
                        **{k:val[k] for k in ['strong_shortfall','nsse','false_intensity','cosine','all_strong_shortfall']}))
        df=pd.DataFrame([v for v in records if v['split']==split])
        roll[split]={}
        for arm in ['R171','R174']:
            d=df[df.model==arm].rename(columns={'adapter':'arm'});summ={e:summarize(v) for e,v in d.groupby('arm')}
            roll[split][arm]=dict(means=summ,
                consensus_vs_serving=paired(d,'ordinary_adapter','consensus64'),
                frozen_vs_serving=paired(d,'ordinary_adapter','frozen_pair'))
        print(split,stats[split],[(a,roll[split][a]['means']) for a in ['R171','R174']],flush=True)
    pd.DataFrame(records).to_csv(HERE/'cells.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    (HERE/'result.json').write_text(json.dumps(dict(matching=stats,panels=roll),indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('package',type=Path);a=p.parse_args();main(a.package)
