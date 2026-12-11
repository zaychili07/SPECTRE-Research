import argparse,sys
from pathlib import Path
from collections import defaultdict,Counter
import numpy as np
from proposals import HERE,TOL,H2O,save,zipped,nom,evaluate
from threadpoolctl import threadpool_limits


def close_profile(r,p):
    return (len(r['dm'])==len(p['dm']) and np.allclose(r['dm'],p['dm'],atol=1e-5,rtol=0) and
            np.allclose(r['dw'],p['dw'],atol=1e-6,rtol=0))


def prepare(base):
    sys.path.insert(0,str(base))
    from study import parents,partition,load_rows,get_lock,components
    from vertices import peer_index
    from mechanism import initial_score
    policy,gaps,heads=get_lock();bs=parents();out={}
    for split in ('calibration','historical','clean_dev'):
        rows=([r for r in load_rows('train') if not partition(r)] if split=='calibration' else load_rows('historical')
              if split=='historical' else [r for r in load_rows('dev') if r['key']!='HVKAFWVJCVJLRM'])
        cells=components(rows,bs,gaps,heads);peers=peer_index(rows);info=[];by_key=defaultdict(dict)
        for j,r in enumerate(rows):by_key[r['key']][r['program']]=j
        preds={'authentic':[],'mismatched':[]};old=[];counts=Counter();prec_delta=[]
        for i,(r,c) in enumerate(zip(rows,cells,strict=True)):
            idx=np.flatnonzero(~c['old_allowed']);a=initial_score(c,policy)
            e=c['m'][idx[np.argsort(-a[idx],kind='stable')]];old.append(dict(old=c['old'],extra=e,all=c['m']))
            keys='dry_scans' if split=='historical' else 'intact_source_titles'
            if any(set(r[keys])&set(rows[j][keys]) for j in peers[i]):raise ValueError('Shared acquisition')
            js=[j for j in peers[i] if abs(rows[j]['dry_prec']-r['wet_prec']-H2O)<=TOL]
            counts['incompatible_alternate_scans_removed']+=len(peers[i])-len(js)
            counts['identical_or_near_duplicate_outcomes_audited']+=sum(close_profile(rows[j],r) for j in js)
            prog={rows[j]['program'] for j in js}
            if js:
                elig=[(k,pr) for k,pr in by_key.items() if set(pr)>=prog|{r['program']} and rows[pr[r['program']]]['scaffold']!=r['scaffold']
                   and all(abs(rows[pr[z]]['wet_prec']-rows[pr[r['program']]]['wet_prec'])<=TOL for z in prog)]
            else:elig=[]
            if elig:
                _,other=min(elig,key=lambda it:(abs(rows[it[1][r['program']]]['wet_prec']-r['wet_prec']),it[0]))
                ds=[other[z] for z in sorted(prog)];prec_delta.append(abs(rows[other[r['program']]]['wet_prec']-r['wet_prec']))
                counts['paired_comparison_scans']+=1
            else:ds=[];js=[]
            info.append(dict(key=r['key'],program=r['program'],alternate_programs=[rows[j]['program'] for j in js]))
            for name,source in [('authentic',js),('mismatched',ds)]:
                if source:
                    raw=(np.concatenate([rows[j]['dm'] for j in source]),np.concatenate([rows[j]['dw'] for j in source]),
                         np.zeros(sum(len(rows[j]['dm']) for j in source),int))
                    new,fam,v=nom(raw,None,c['m'],r['wet_prec'])
                else:new=v=np.array([]);fam=np.array([],int)
                take=min(32,len(new),len(e))
                preds[name].append(dict(added=new[:take],family=fam[:take],universe=v,
                    roster=np.sort(np.r_[c['old'],e[:len(e)-take],new[:take]])))
        results={k:evaluate(rows,old,pr)[0] for k,pr in preds.items()}
        results['comparison']=dict(**counts,median_comparator_precursor_difference_Da=float(np.median(prec_delta)))
        out[split]=results
        print(split,[(k,results[k]['counts']['gained_strong'],results[k]['counts']['lost_strong']) for k in preds],flush=True)
    save(HERE/'intervention_results.json',out)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('r174',type=Path)
    with threadpool_limits(1):prepare(p.parse_args().r174)
