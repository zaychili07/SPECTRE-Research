from pathlib import Path
import collections,sys
import numpy as np
from functools import lru_cache
from np_study import HERE,PROJECT,save,get,dump,sha
from energy_rank import cost,predicted_profiles,load_gz
from profile_features import aggregate

def run():
    from score170 import query_vector,score_packed,load_model
    from common162 import identity
    from competition import ADDUCTS as known_adducts,polarity
    ADDUCTS={k.upper():v for k,v in known_adducts.items()}
    from rdkit import RDLogger
    RDLogger.DisableLog('rdApp.*')
    obs=get(HERE/'np_inputs.json.gz');primary=get(HERE/'np_forecasts.json.gz');profile=dict(np.load(HERE.parent/'profile/profile_model.npz'))
    bank=PROJECT/'spectre148/r146assets'
    B={k:np.load(bank/(k+'.npy'),mmap_mode='r') for k in ('key','fp','mass','smiles_ptr','src')}
    ids=B['key'];wanted={k for r in primary.values() for k in r['keys']};bytewant=np.array(sorted(wanted),dtype='S14')
    ref={}
    for i in range(0,len(ids),100000):
        part=ids[i:i+100000];choices=np.flatnonzero(np.isin(part,bytewant))
        for j in choices:ref[part[j].decode()]=int(i+j)
    assert len(ref)==len(wanted)
    sb=np.memmap(bank/'smiles.bin','u1','r')
    @lru_cache(90000)
    def sm(i):
        a,b=B['smiles_ptr'][i:i+2];return sb[a:b].tobytes().decode()
    model=load_model();pro={q:aggregate(rows) for q,rows in obs.items()};conditions={q:tuple(sorted(set(p)&set(profile['conditions']))) for q,p in pro.items()}
    out={}
    for q,r in primary.items():
        matches=[s for s in obs if s!=q and conditions[q] and conditions[s]==conditions[q]]
        if not matches or not len(r['keys']):continue
        p0=np.median([a['precursor_mz'] for a in obs[q]])
        other=min(matches,key=lambda s:(abs(p0-np.median([a['precursor_mz'] for a in obs[s]])),s))
        matched={s:y for s,y in pro[other].items() if s in conditions[q]}
        raw=np.array([ref[k] for k in r['keys']]);keep=np.array([ref[k] for k in r['shortlist']]);rix=np.searchsorted(raw,keep);assert np.array_equal(raw[rix],keep)
        fit=score_packed(B['fp'][raw],query_vector(obs[q],model),model);score=(fit-np.median(fit))/max(np.std(fit),.04)
        centers=[a['precursor_mz']-ADDUCTS[a['adduct'].upper()][0] for a in obs[q] if a['adduct'].upper() in ADDUCTS and polarity(a)==ADDUCTS[a['adduct'].upper()][1]]
        center=np.array(centers);score=score-.25*np.log1p((np.median(abs(B['mass'][raw,None]-center[None,:])/center[None,:]*1e6,axis=1)/6)**2)
        names=[sm(int(i)) for i in keep];good,pars=predicted_profiles(names,matched,profile);shift=cost(pars,matched,len(names))[0]
        logodds=np.log((r['total']-r['in_catalog']+1)/(r['in_catalog']+1))
        heads={}
        for label,left in [('parent',score[rix]),('source',score[rix]+logodds*((B['src'][keep]&1)>0))]:
            orig=np.lexsort((keep,-left));assert [names[i] for i in orig[:25]]==r['head'][label]
            idx=orig.copy();sel=np.flatnonzero(good[idx]);ii=idx[sel]
            idx[sel]=ii[np.lexsort((keep[ii],-(left[ii]+.5*shift[ii])))]
            heads[label]=[names[i] for i in idx[:25]]
        out[q]=dict(donor=other,head=heads)
    dump(HERE/'shuffled_forecast.json.gz',out)
    save(HERE/'shuffled_lock.json',dict(code=sha(__file__),protocol=sha(HERE/'controls_protocol.md'),base=sha(HERE/'np_forecasts.json.gz'),shuffled=sha(HERE/'shuffled_forecast.json.gz')))
    return out

def grade():
    from common162 import identity
    from grade162 import official
    import official_metric
    for fn in ('canonicalize_smiles_to_ik14','heavy_atom_composition'):
        setattr(official_metric,fn,lru_cache(160000)(getattr(official_metric,fn)))
    import pyarrow.parquet as pq
    from rdkit import RDLogger
    RDLogger.DisableLog('rdApp.*')
    truth=get(HERE/'np_labels.json.gz');mask=get(HERE/'np_forecasts.json.gz');shuff=get(HERE/'shuffled_forecast.json.gz')
    first=load_gz(HERE.parent/'profile'/'training_profile.json.gz')['smiles'];gset=set(np.load(PROJECT/'spectre168/wide/bank.npz')['keys'])
    ds=pq.read_table(PROJECT/'spectre163/work/measured.parquet',columns=['key','sm']).to_pylist();second={str(r['key']):r['sm'] for r in ds if r['key'] in gset}
    assert len(second)==len(gset),(len(second),len(gset))
    ident=lru_cache(130000)(identity)
    target_comps={official_metric.heavy_atom_composition(s) for q in truth.values() for s in q['smiles']}
    pkeys,skeys=({ident(v) for v in candidates.values() if official_metric.heavy_atom_composition(v) in target_comps} for candidates in (first,second));p14={i[0] for i in pkeys if i};s14={i[0] for i in skeys if i}
    ids=[];overlap={}
    for q,y in truth.items():
        actual={ident(s) for s in y['smiles']};keys={i[0] for i in actual if i}
        overlap[q]=dict(raw_r175=y['raw'] in first,raw_r170=y['raw'] in second,organizer_r175=bool(pkeys&actual),organizer_r170=bool(skeys&actual),connectivity_r175=bool(keys&p14),connectivity_r170=bool(keys&s14))
        if not any(overlap[q].values()):ids.append(q)
    totals={k:sum(v[k] for v in overlap.values()) for k in next(iter(overlap.values()))}
    cfg={}
    for group,cohort in [('all_clean',ids),('clean_with_control',[q for q in ids if q in shuff])]:
        res={}
        for channel in ('parent','source','parent_profile','source_profile','parent_shuffle','source_shuffle'):
            if channel.endswith('_shuffle') and group=='all_clean':continue
            orders={q:(shuff[q]['head'][channel[:-8]] if channel.endswith('_shuffle') else mask[q]['head'][channel]) for q in cohort}
            rr={}
            for q,ss in orders.items():
                keys={ident(s) for s in truth[q]['smiles']}
                comps={k[1] for k in keys if k}
                rank=next((i for i,s in enumerate(ss,1) if official_metric.heavy_atom_composition(s) in comps and ident(s) in keys),0);rr[q]=1/rank if rank else 0.
            present=[q for q in cohort if orders[q]]
            m=official(present,truth,orders)*len(present)/len(cohort)
            assert abs(m-np.mean(list(rr.values())))<1e-12
            res[channel]=dict(mrr25=m,first=sum(v==1 for v in rr.values()),top25=sum(v>0 for v in rr.values()),rr=rr)
        cmp={}
        rng=np.random.default_rng(175);bb=rng.integers(len(cohort),size=(8000,len(cohort)))
        for a,b in [('parent_profile','parent_shuffle'),('source_profile','source_shuffle'),('source','parent'),('source_profile','source'),('parent_profile','parent')]:
            if b not in res:continue
            d=np.array([res[a]['rr'][q]-res[b]['rr'][q] for q in cohort]);cmp[a+' - '+b]=dict(mean=d.mean(),ci=np.quantile(d[bb].mean(1),[.025,.975]).tolist())
        cfg[group]=dict(n=len(cohort),result={k:{n:v for n,v in r.items() if n!='rr'} for k,r in res.items()},compare=cmp)
    save(HERE/'controls.json',dict(training_identity_overlap=totals,overlap_paths=overlap,cohorts=cfg))
    print(totals,cfg,flush=True)
if __name__=='__main__':
    import json
    if len(sys.argv)==1:run()
    grade()
