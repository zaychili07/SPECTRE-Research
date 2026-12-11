"""Explore whether the same fixed catalog prior transfers to the two exposed commercial panels."""
from functools import lru_cache
from np_study import HERE,PROJECT,get,save,dump,sha
import numpy as np
PANELS={'AP':PROJECT/'spectre166/panel','AQ':PROJECT/'spectre166/external/full_panel'}

def predict():
    from common162 import cases
    from competition import ADDUCTS,polarity
    from score170 import query_vector,score_packed,load_model
    adduct={k.upper():v for k,v in ADDUCTS.items()}
    src=PROJECT/'spectre148/r146assets'
    d={n:np.load(src/(n+'.npy'),mmap_mode='r') for n in ('mass','sorted','src','key','smiles_ptr','fp')}
    sb=np.memmap(src/'smiles.bin','u1',mode='r')
    @lru_cache(40000)
    def sm(i):
        a,b=d['smiles_ptr'][i:i+2];return sb[a:b].tobytes().decode()
    order=d['sorted'];mass=d['mass'][order];model=load_model();out={}
    for panel,path in PANELS.items():
        out[panel]={}
        for q,rows in sorted(cases(path/'masked.parquet').items()):
            ranges=[]
            for r in rows:
                a=adduct.get(r['adduct'].upper());p=r['precursor_mz']
                if a and p is not None and polarity(r)==a[1]:ranges.append((p-a[0],max(.005,abs(p)*23e-6)))
            pool=np.unique(np.concatenate([order[np.searchsorted(mass,c-w):np.searchsorted(mass,c+w,side='right')] for c,w in ranges])) if ranges else np.empty(0,dtype=int)
            out[panel][q]=dict(parent=[],source=[],keys=[],coconut=[])
            if not len(pool):continue
            c=np.array([m for m,w in ranges])
            err=np.median(abs(d['mass'][pool,None]-c)/c*1e6,axis=1)
            fit=score_packed(d['fp'][pool],query_vector(rows,model),model)
            s=(fit-np.median(fit))/max(np.std(fit),.04)-.25*np.log1p((err/6)**2)
            inside=(d['src'][pool]&1)>0
            prior=np.log((len(pool)-inside.sum()+1)/(inside.sum()+1))
            for name,score in [('parent',s),('source',s+inside*prior)]:
                ids=pool[np.lexsort((pool,-score))[:25]]
                out[panel][q][name]=[sm(int(i)) for i in ids]
            out[panel][q].update(keys=d['key'][pool].astype('U').tolist(),coconut=d['key'][pool[inside]].astype('U').tolist())
    dump(HERE/'commercial_forecasts.json.gz',out)
    save(HERE/'commercial_lock.json',dict(code=sha(__file__),forecasts=sha(HERE/'commercial_forecasts.json.gz')))

def grade():
    import json,official_metric
    from common162 import identity
    from grade162 import official
    for fn in ('canonicalize_smiles_to_ik14','heavy_atom_composition'):
        setattr(official_metric,fn,lru_cache(120000)(getattr(official_metric,fn)))
    out=get(HERE/'commercial_forecasts.json.gz');stats={}
    for panel,orders in out.items():
        y=json.loads((PANELS[panel]/'answers.json').read_text());ids=sorted(orders)
        r={}
        for arm in ('parent','source'):
            rr=[]
            for q in ids:
                ref={identity(s) for s in y[q]['smiles']};comps={k[1] for k in ref}
                rr.append(next((1/i for i,s in enumerate(orders[q][arm],1) if official_metric.heavy_atom_composition(s) in comps and identity(s) in ref),0))
            has=[q for q in ids if orders[q][arm]];og=official(has,y,{q:orders[q][arm] for q in has})*len(has)/len(ids) if has else 0.
            assert abs(og-np.mean(rr))<1e-12
            r[arm]=dict(score=og,first=sum(t==1 for t in rr),top25=sum(t>0 for t in rr),rr=rr)
        d=np.array(r['source']['rr'])-r['parent']['rr'];bb=np.random.default_rng(175).integers(len(d),size=(8000,len(d)))
        r['delta']=dict(mean=d.mean(),ci=np.quantile(d[bb].mean(1),[.025,.975]).tolist())
        stats[panel]=dict(n=len(ids),raw_catalog_ceiling=sum(bool(set(y[q]['raw_keys'])&set(orders[q]['keys'])) for q in ids),
          raw_coconut_ceiling=sum(bool(set(y[q]['raw_keys'])&set(orders[q]['coconut'])) for q in ids),metrics=r)
    save(HERE/'commercial_control.json',stats)

if __name__=='__main__':
    predict()
    grade()
