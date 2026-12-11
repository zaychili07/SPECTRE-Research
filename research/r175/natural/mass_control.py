"""Precursor-only and catalog-conditioned baselines on identical resolved mass windows."""
from functools import lru_cache
import numpy as np
from np_study import HERE, PROJECT, get, dump, save, sha

def run():
    from competition import ADDUCTS, polarity
    adducts = {k.upper():v for k,v in ADDUCTS.items()}
    src = PROJECT/'spectre148/r146assets'
    db = {n: np.load(src / (n+'.npy'),mmap_mode='r') for n in ('mass','sorted','src','key','smiles_ptr')}
    stream = np.memmap(src/'smiles.bin','u1',mode='r')
    def smiles(i):
        a,b=db['smiles_ptr'][i:i+2]
        return stream[a:b].tobytes().decode()
    observations, primary = get(HERE/'np_inputs.json.gz'), get(HERE/'np_forecasts.json.gz')
    sorter = db['sorted']
    masses = db['mass'][sorter]
    results={}
    for q,rows in observations.items():
        ranges=[]
        for row in rows:
            offset = adducts.get(row['adduct'].upper())
            if offset and polarity(row)==offset[1] and row['precursor_mz'] is not None:
                value=row['precursor_mz']
                ranges.append((value-offset[0],max(.005,abs(value)*23e-6)))
        pool = np.unique(np.concatenate([sorter[np.searchsorted(masses,c-w):np.searchsorted(masses,c+w,side='right')] for c,w in ranges])) if ranges else np.empty(0,dtype=int)
        assert db['key'][pool].astype('U').tolist()==primary[q]['keys']
        results[q]={'mass':[],'mass_source':[]}
        if not len(pool):
            continue
        centers=np.array([c for c,w in ranges])
        err=np.median(abs(db['mass'][pool,None]-centers[None,:])/centers[None,:]*1e6,axis=1)
        base=-.25*np.log1p((err/6)**2)
        is_coconut=(db['src'][pool]&1)>0
        prior=np.log((len(pool)-is_coconut.sum()+1)/(is_coconut.sum()+1))*is_coconut
        for name,score in [('mass',base),('mass_source',base+prior)]:
            order=np.lexsort((pool,-score))[:25]
            results[q][name]=[smiles(i) for i in pool[order]]
    dump(HERE/'mass_forecasts.json.gz',results)
    save(HERE/'mass_lock.json',dict(code=sha(__file__),protocol=sha(HERE/'mass_control_protocol.md'),forecasts=sha(HERE/'mass_forecasts.json.gz'),base=sha(HERE/'np_forecasts.json.gz')))

def grade():
    import official_metric
    from grade162 import official
    from common162 import identity
    for fn in ('canonicalize_smiles_to_ik14','heavy_atom_composition'):
        setattr(official_metric,fn,lru_cache(120000)(getattr(official_metric,fn)))
    results,truth=get(HERE/'mass_forecasts.json.gz'),get(HERE/'np_labels.json.gz')
    stats={}
    for arm in ('mass','mass_source'):
        ranks={}
        for q,entry in results.items():
            answers={identity(s) for s in truth[q]['smiles']}
            comps={a[1] for a in answers}
            ranks[q]=next((i for i,s in enumerate(entry[arm],1) if official_metric.heavy_atom_composition(s) in comps and identity(s) in answers),0)
        orders={q:r[arm] for q,r in results.items()}
        ids=[q for q,s in orders.items() if s]
        score=official(ids,truth,orders)*len(ids)/len(results)
        assert abs(score-np.mean([1/r if r else 0. for r in ranks.values()]))<1e-12
        stats[arm]=dict(score=score,first=sum(r==1 for r in ranks.values()),top25=sum(r>0 for r in ranks.values()),ranks=ranks)
    save(HERE/'mass_control.json',stats)

if __name__=='__main__':
    run()
    grade()
