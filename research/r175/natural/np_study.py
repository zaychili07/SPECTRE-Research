"""Public NP molecular proxy with a fixed source prior and the commercial profile recovery."""
import argparse,csv,gzip,hashlib,json,os,sys
from collections import defaultdict,Counter
from functools import lru_cache
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
PROJECT=Path(os.environ.get('SPECTRE_PROJECT','/workspace/scratch/55dc287f2409'))
sys.path.insert(0,str(HERE.parent/'profile'))
ARMS=('parent','parent_profile','source','source_profile','coconut')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,j):p.write_text(json.dumps(j,indent=2,sort_keys=True,allow_nan=False)+'\n')
def dump(p,j):
    with gzip.GzipFile(str(p),'wb',mtime=0) as f:f.write(json.dumps(j,separators=(',',':'),allow_nan=False).encode())
def get(p):return json.load(gzip.open(p))
def mask():
    import pyarrow.parquet as pq
    cols=['inchikey14','normalized_smiles','adduct','ionization_mode','instrument_type','collision_energy_ev','precursor_mz','ms2_mzs','ms2_normalized_intensities']
    rows=pq.read_table(PROJECT/'spectre148/source/train.parquet',columns=cols,filters=[('ingest_lib','=','enveda-np-examples')]).to_pylist()
    by=defaultdict(list);names=defaultdict(set)
    for r in rows:
        key=r.pop('inchikey14');names[key].add(r.pop('normalized_smiles'));by[key].append(r)
    ids={k:'NP%03d'%(i+1) for i,k in enumerate(sorted(by,key=lambda k:hashlib.sha256(('R175 masked | '+k).encode()).digest()))}
    dump(HERE/'np_inputs.json.gz',{ids[k]:v for k,v in by.items()})
    dump(HERE/'np_labels.json.gz',{ids[k]:dict(raw=k,smiles=sorted(v)) for k,v in names.items()})
def predict():
    from score170 import query_vector,score_packed,load_model
    from competition import ADDUCTS as known_adducts,polarity
    ADDUCTS={k.upper():v for k,v in known_adducts.items()}
    from energy_rank import cost,predicted_profiles
    from profile_features import aggregate
    import rdkit.RDLogger as logger
    logger.DisableLog('rdApp.*')
    src=PROJECT/'spectre148/r146assets';ctx={n:np.load(src/(n+'.npy'),mmap_mode='r') for n in ('mass','sorted','fp','src','key','smiles_ptr')}
    sb=np.memmap(src/'smiles.bin','u1',mode='r')
    @lru_cache(160000)
    def smiles(i):
        a,b=ctx['smiles_ptr'][i:i+2];return sb[a:b].tobytes().decode()
    order=ctx['sorted'];masses=ctx['mass'][order];model=load_model()
    profile=dict(np.load(HERE.parent/'profile/profile_model.npz'));obs=get(HERE/'np_inputs.json.gz')
    results={};masked={}
    for seq,(q,rows) in enumerate(sorted(obs.items())):
        widths=[]
        for r in rows:
            a=(r['adduct'] or '').upper();delta=ADDUCTS.get(a)
            if delta is None or polarity(r)!=delta[1] or r['precursor_mz'] is None:continue
            center=r['precursor_mz']-delta[0];width=max(.005,abs(r['precursor_mz'])*23e-6);widths.append((center,width))
        cut=[order[np.searchsorted(masses,c-w):np.searchsorted(masses,c+w,side='right')] for c,w in widths]
        raw=np.unique(np.concatenate(cut)) if cut else np.empty(0,dtype=int)
        fields=aggregate(rows);use=set(fields)&set(profile['conditions'])
        if not len(raw):
            results[q]=dict(total=0,in_catalog=0,profile=bool(use),sig=sorted(use),head={a:[] for a in ARMS},shortlist=[],keys=[]);continue
        ckeys=ctx['key'][raw].astype('U');coco=(ctx['src'][raw]&1)>0
        mass=ctx['mass'][raw];centers=np.array([c for c,w in widths])
        delta=np.median(abs(mass[:,None]-centers[None,:])/centers[None,:]*1e6,axis=1)
        fit=score_packed(ctx['fp'][raw],query_vector(rows,model),model)
        s=(fit-np.median(fit))/max(np.std(fit),.04)-.25*np.log1p((delta/6)**2)
        n_in=int(coco.sum());logodds=np.log((len(s)-n_in+1)/(n_in+1))
        s1=s+logodds*coco
        def rank(score):return np.lexsort((raw,-score))
        rb,rs=rank(s),rank(s1);rc=rb[coco[rb]]
        keep=np.unique(np.r_[rb[:256],rs[:256],rc[:256]])
        names=[smiles(int(raw[i])) for i in keep];good=np.ones(len(keep),bool);change=np.zeros(len(keep))
        if use:
            good,p=predicted_profiles(names,fields,profile);change=cost(p,fields,len(names))[0]
        def ranked(values,eligible):
            indices=np.flatnonzero(eligible)
            return indices[np.lexsort((raw[keep[indices]],-values[indices]))]
        def plus(values):
            idx=ranked(values,np.ones(len(keep),bool))
            selected=np.flatnonzero(good[idx]);ii=idx[selected]
            idx[selected]=ii[np.lexsort((raw[keep[ii]],-(values[ii]+.5*change[ii])))]
            return idx
        vals={'parent':ranked(s[keep],np.ones(len(keep),bool)),'source':ranked(s1[keep],np.ones(len(keep),bool)),
              'coconut':ranked(s[keep],coco[keep]),'parent_profile':plus(s[keep]),'source_profile':plus(s1[keep])}
        h={k:[names[i] for i in ix[:25]] for k,ix in vals.items()}
        # Record raw connectivity keys for catalog-coverage diagnosis, separate from organizer scoring.
        results[q]=dict(total=len(raw),in_catalog=n_in,profile=bool(use),sig=sorted(use),head=h,shortlist=ckeys[keep].tolist(),keys=ckeys.tolist(),coconut_keys=ckeys[coco].tolist())
        if seq%50==0:print('predicted',seq,flush=True)
    dump(HERE/'np_forecasts.json.gz',results)
    save(HERE/'forecast_lock.json',dict(code=sha(__file__),protocol=sha(HERE/'protocol.md'),profile=sha(HERE.parent/'profile/profile_model.npz'),public_inputs=sha(HERE/'np_inputs.json.gz'),forecasts=sha(HERE/'np_forecasts.json.gz')))
def grade():
    from common162 import identity
    from grade162 import official
    import official_metric
    for fn in ('canonicalize_smiles_to_ik14','heavy_atom_composition'):
        setattr(official_metric,fn,lru_cache(160000)(getattr(official_metric,fn)))
    pred=get(HERE/'np_forecasts.json.gz');truth=get(HERE/'np_labels.json.gz')
    assert sha(HERE/'np_forecasts.json.gz')==json.loads((HERE/'forecast_lock.json').read_text())['forecasts']
    training=get(HERE.parent/'profile/training_profile.json.gz')['smiles']
    r170training=set(np.load(PROJECT/'spectre168/wide/bank.npz')['keys'].tolist())
    canonical=lru_cache(120000)(identity);cases={};stats={};by=defaultdict(list)
    for q,r in pred.items():
        g=truth[q];target={canonical(s) for s in g['smiles']};grp=g['raw']
        comps={i[1] for i in target if i}
        ranks={k:next((i for i,s in enumerate(h,1) if official_metric.heavy_atom_composition(s) in comps and canonical(s) in target),0) for k,h in r['head'].items()}
        cases[q]=dict(ranks=ranks,pool=r['total'],coconut=r['in_catalog'],supported=r['profile'],raw_in_catalog=grp in r['keys'],raw_in_shortlist=grp in r['shortlist'],
                      raw_in_coconut=grp in r.get('coconut_keys',()),overlap=grp in training or grp in r170training)
    for name,queries in [('all',sorted(cases)),('supported',sorted(q for q,v in cases.items() if v['supported'])),('clean',sorted(q for q,v in cases.items() if not v['overlap']))]:
        metrics={}
        for a in ARMS:
            order={q:pred[q]['head'][a] for q in queries}
            ranks=np.array([cases[q]['ranks'][a] for q in queries])
            mrr=float(np.mean(np.where(ranks>0,1/np.maximum(1,ranks),0)))
            # Organizer rejects empty lists or missing rows; report this case explicitly and handle absent ranks with zeros.
            present=[q for q in queries if order[q]]
            og=float(official(present,truth,order)*len(present)/len(queries)) if present else 0.
            assert abs(og-mrr)<1e-12,(og,mrr)
            metrics[a]=dict(mrr25=og,first=int(sum(ranks==1)),top3=int(sum((ranks>0)&(ranks<=3))),top25=int(sum(ranks>0)))
        rng=np.random.default_rng(175);bb=rng.integers(len(queries),size=(8000,len(queries)));comparisons={}
        for arm,base in [('source','parent'),('parent_profile','parent'),('source_profile','source')]:
            ds=np.array([(1/cases[q]['ranks'][arm] if cases[q]['ranks'][arm] else 0)-(1/cases[q]['ranks'][base] if cases[q]['ranks'][base] else 0) for q in queries])
            comparisons[arm+' minus '+base]=dict(delta=float(ds.mean()),ci95=np.quantile(ds[bb].mean(1),[.025,.975]).tolist(),
                                                 improved=int((ds>0).sum()),harmed=int((ds<0).sum()))
        stats[name]=dict(n=len(queries),metrics=metrics,comparison=comparisons)
    save(HERE/'np_result.json',dict(scans=1184,molecules=len(cases),profile_supported=sum(v['supported'] for v in cases.values()),overlap=sum(v['overlap'] for v in cases.values()),
         coverage_raw_key={k:sum(v[k] for v in cases.values()) for k in ('raw_in_catalog','raw_in_shortlist','raw_in_coconut')},
         median_pool=float(np.median([v['pool'] for v in cases.values()])),stats=stats,cases=cases))
    print(stats['all'],flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['project','grade']);a=p.parse_args()
    if a.action=='project':mask();predict()
    grade()
