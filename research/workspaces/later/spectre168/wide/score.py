"""Apply the R168 broad screen to masked spectra, neutral-mass CIDs and R167 heads."""
import argparse
from functools import lru_cache
from pathlib import Path
import time

import numpy as np
from rdkit import RDLogger
from common162 import cases, identity, read, read_orders, save, sha, write_orders
from spectra156 import structure
from retrieval148 import PubCatalog, StructureReader
from public154 import mass_offsets
import run as rt
from predict import projection
from neighbor import Reference, evidence
from reference import HERE,MASS,BASE

CONFIGS = {'baseline':(0.,0), 'head035':(.35,0),'head070':(.70,0),
           'select035':(.35,3),'select070':(.70,3),'limited':(.70,1)}
SPLITS = {'AP':(BASE/'spectre166/panel',BASE/'spectre167/adduct/orders/internal/strong.csv'),
          'AQ':(BASE/'spectre166/external/full_panel',BASE/'spectre167/adduct/orders/external/strong.csv'),
          'AR':(BASE/'spectre167/confirmation/work', BASE/'spectre167/confirmation/predictions/r167.csv')}
@lru_cache(30000)
def chemistry(sm):
    return structure(sm)

def scaler(a):
    return np.median(a,axis=0),np.maximum(a.std(axis=0),1e-7)

def direct_arrays(pub, rows):
    spans=mass_offsets(pub,rows)
    if not spans: return np.array([],dtype='u4'),np.array([],dtype='f4')
    offsets=np.unique(np.concatenate([np.arange(lo,hi) for lo,hi in spans]))
    cids,rev=np.unique(pub.members[offsets],return_inverse=True)
    masses=pub.mass[pub.ptr.searchsorted(offsets,'right')-1]
    err=np.full(len(cids),np.inf)
    np.minimum.at(err,rev,masserr(rows,masses))
    return cids,err

def masserr(rows,masses):
    neutral=np.array([r['precursor_mz']-MASS[ad] for r in rows if (ad:=str(r.get('adduct') or '').upper()) in MASS])
    if not len(neutral):return np.zeros(len(masses))
    return np.median(np.abs((masses[:,None]-neutral)/neutral)*1e6,axis=1)

def orders(scores, head, outsiders, headlocal, headglobal, newidx):
    sm=np.array([*head,*outsiders])
    ranks,local,global_=scores
    rank=np.r_[headlocal[:,0],ranks[newidx]]
    localrank=np.r_[headlocal[:,1],local[newidx]]
    globalrank=np.r_[headglobal,global_[newidx]]
    outs={}
    for name,(weight,maximum) in CONFIGS.items():
        n=len(sm) if maximum else len(head)
        prior=np.r_[np.arange(1,26),np.full(n-25,50)]
        value=-np.log(prior)-weight*np.log(np.maximum(rank[:n],1))
        selected=[]
        novel=0
        for i in np.argsort(-value,kind='stable'):
            if i>=25:
                if novel>=maximum:continue
                if len(selected)==0 and (localrank[i]>10 or globalrank[i]>10):continue
                novel+=1
            selected.append(i)
            if len(selected)==25:break
        outs[name]=sm[selected].tolist()
    return outs

def all_ranks(v):
    return 1+len(v)-np.searchsorted(np.sort(v),v,side='right')

def score_case(c,rows,head,reference,pub,fpids,morgan,reader,outdir):
    cids,err=direct_arrays(pub,rows)
    if not len(cids):
        np.savez_compressed(outdir/(c+'.npz'),cid=cids,score=err,local_cid=cids,head_score=np.zeros(len(head)))
        return {k:list(head) for k in CONFIGS},dict(cids=0,neighbors=0)
    i=fpids.searchsorted(cids)
    if i.max()>=len(fpids) or not np.array_equal(fpids[i],cids):raise ValueError('CID fingerprint coverage mismatch')
    fp=np.asarray(morgan[i])
    donor=reference.donors(rows)
    fv,rev=projection(rows),rt.query(rows)
    head_fp=np.ascontiguousarray([chemistry(s)[0][:128] for s in head]);m=np.asarray([chemistry(s)[1] for s in head])
    def features(f):
        return np.column_stack([evidence(f,reference,donor),rt.bit_score(f,fv),rt.bit_score(f,rev)])
    x=features(fp);summary=scaler(x)
    def transform(v,e):
        z=np.clip((v-summary[0])/summary[1],-10,10)
        local=.40*z[:,0]+.25*z[:,1]+.35*z[:,2]
        global_=(z[:,3]+z[:,4])*.5
        penalty=.25*np.log1p((e/6.)**2)
        return .60*local+.40*global_-penalty,local-penalty,global_-penalty
    sc,loc,glo=transform(x,err)
    hs,hl,hg=transform(features(head_fp),masserr(rows,m))
    ranked=np.argsort(-sc,kind='stable'); lr=np.argsort(-loc,kind='stable')
    upper=ranked[:1000];lower=lr[:1000]
    seen={identity(s) for s in head}
    candidates=[];newix=[]
    # Each concrete structure gets one place even if several equivalent CIDs occur.
    pool=ranked[:100]
    decoded={int(j):reader.smiles(int(cids[j])) for j in sorted(pool,key=lambda j:int(cids[j]))}
    for j in pool:
        s=decoded[int(j)]
        if not s:continue
        k=identity(s)
        if not k or k in seen:continue
        seen.add(k);newix.append(j);candidates.append(s)
        if len(newix)>=40:break
    newix=np.asarray(newix,dtype=int)
    def flank(v,h):
        return 1+len(v)-np.searchsorted(np.sort(v),h,side='right')
    outs=orders(tuple(all_ranks(v) for v in (sc,loc,glo)),head,candidates,
        np.column_stack([flank(sc,hs),flank(loc,hl)]),flank(glo,hg),newix)
    np.savez_compressed(outdir/(c+'.npz'),cid=cids[upper],score=sc[upper].astype('f4'),local_cid=cids[lower],
        local_top_score=loc[lower].astype('f4'),full_cids=cids,full_score=sc.astype('f4'),full_local=loc.astype('f4'),
        head=np.asarray(head),head_score=hs.astype('f4'),head_local=hl.astype('f4'),
        donor_count=len(donor[0]),donor_strength=donor[3],novel=np.asarray(candidates))
    return outs,dict(cids=len(cids),neighbors=len(donor[0]),spectral_similarity=round(donor[3],7))

def apply(masked,headfile,cache,outdir,selection=None):
    outdir.mkdir(parents=True,exist_ok=True)
    rd=cases(masked);heads=read_orders(headfile)
    if set(rd)!=set(heads):raise ValueError('Input molecule coverage differs')
    ref=Reference();pub=PubCatalog(rt.CAT);reader=StructureReader(rt.CAT)
    ids=np.load(cache/'ids.npy',mmap_mode='r');matrix=np.load(cache/'morgan.npy',mmap_mode='r')
    outputs={k:{} for k in CONFIGS};metadata={};start=time.monotonic()
    for c,rs in sorted(rd.items()):
        h,d=score_case(c,rs,heads[c],ref,pub,ids,matrix,reader,outdir);metadata[c]=d
        for k in CONFIGS:outputs[k][c]=h[k]
        if len(metadata)%12==0:print(outdir.name,len(metadata),round(time.monotonic()-start,1),flush=True)
    for k,h in outputs.items():write_orders(outdir/(k+'.csv'),h)
    if selection is not None:
        policy=read(selection);write_orders(outdir/'selected.csv',outputs[policy['selected']])
    save(outdir/'receipt.json',dict(masked=sha(masked),baseline=sha(headfile),cache=sha(cache/'index.json'),
         source=sha(HERE/'reference.json'),queries=metadata,selection=sha(selection) if selection else None,
         outputs={p.name:sha(p) for p in outdir.glob('*.csv')},seconds=round(time.monotonic()-start,2)))

if __name__=='__main__':
    RDLogger.DisableLog('rdApp.*')
    p=argparse.ArgumentParser();p.add_argument('--panel',choices=SPLITS);p.add_argument('--masked',type=Path)
    p.add_argument('--baseline',type=Path);p.add_argument('--cache',type=Path);p.add_argument('--output',type=Path)
    p.add_argument('--selection',type=Path);a=p.parse_args()
    if a.panel:
        directory,baseline=SPLITS[a.panel]
        if a.panel=='AR' and not a.selection:raise ValueError('Select on AP/AQ first')
        apply(directory/'masked.parquet',baseline,directory/'fp',HERE/a.panel,a.selection)
    else:
        apply(a.masked,a.baseline,a.cache,a.output,a.selection)
