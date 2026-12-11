"""Attach continuous measured evidence and mass-catalog ranks to every provided structure."""
import argparse
from pathlib import Path

import numpy as np
from rdkit import RDLogger
from common162 import cases,save,sha
from retrieval148 import PubCatalog
import run as rt
from predict import projection
from neighbor import Reference,evidence
from reference import HERE
from score import SPLITS,direct_arrays,scaler,chemistry,masserr

COLUMNS=('fused_score','measured_score','global_score','fused_rank','measured_rank','global_rank',
         'analog_mean','analog_max','enriched_fingerprint','forward_projection','reverse_projection','log1p_mass_penalty')

def profile(masked,cache,slate_folder,out):
    out.mkdir(parents=True,exist_ok=True);rd=cases(masked)
    ids=np.load(cache/'ids.npy',mmap_mode='r');morgan=np.load(cache/'morgan.npy',mmap_mode='r')
    ref=Reference();catalog=PubCatalog(rt.CAT);counts={}
    for case,rows in sorted(rd.items()):
        source=slate_folder/(case+'.npz')
        dest=out/(case+'.npz')
        with np.load(source) as old:sm=old['sm']
        cids,errors=direct_arrays(catalog,rows);ix=ids.searchsorted(cids)
        if not np.array_equal(ids[ix],cids):raise ValueError('Missing CID fingerprints')
        donor=ref.donors(rows);fv,rev=projection(rows),rt.query(rows)
        def raw(f):
            return np.column_stack([evidence(f,ref,donor),rt.bit_score(f,fv),rt.bit_score(f,rev)])
        if len(cids):
            allx=raw(np.asarray(morgan[ix]));scale=scaler(allx)
        else:
            allx=np.empty((0,5));scale=np.zeros(5),np.ones(5)
        def transform(x,ppm):
            z=np.clip((x-scale[0])/scale[1],-10,10)
            m=.4*z[:,0]+.25*z[:,1]+.35*z[:,2];g=.5*(z[:,3]+z[:,4])
            p=.25*np.log1p((ppm/6.)**2)
            return np.column_stack([.6*m+.4*g-p,m-p,g-p]),z,p
        full=transform(allx,errors)[0]
        cf=[chemistry(str(s)) for s in sm]
        v=raw(np.ascontiguousarray([z[0][:128] for z in cf]));ppm=masserr(rows,np.asarray([z[1] for z in cf]))
        score,z,penalty=transform(v,ppm);ranks=np.column_stack([1+len(full)-np.searchsorted(np.sort(full[:,j]),score[:,j],side='right') for j in range(3)])
        feat=np.column_stack([score,ranks,z,penalty])
        if not np.isfinite(feat).all():raise ValueError('Missing or nonfinite candidate score')
        np.savez_compressed(dest,sm=sm,features=feat.astype('f4'),columns=np.asarray(COLUMNS),
             direct_cids=len(cids),donor_count=len(donor[0]),donor_strength=donor[3],source_sha256=sha(source))
        counts[case]=len(sm)
        if len(counts)%12==0:print(out.name,len(counts),'slates',flush=True)
    save(out/'receipt.json',dict(masked_sha256=sha(masked),features=COLUMNS,cases=counts,
         bank_sha256=sha(HERE/'reference.json'),script_sha256=sha(Path(__file__))))
if __name__=='__main__':
    RDLogger.DisableLog('rdApp.*')
    p=argparse.ArgumentParser();p.add_argument('--panel',choices=SPLITS);p.add_argument('--masked',type=Path)
    p.add_argument('--cache',type=Path);p.add_argument('--slates',type=Path,required=True);p.add_argument('--output',type=Path,required=True)
    a=p.parse_args()
    if a.panel:
        d=SPLITS[a.panel][0];profile(d/'masked.parquet',d/'fp',a.slates,a.output)
    else:profile(a.masked,a.cache,a.slates,a.output)
