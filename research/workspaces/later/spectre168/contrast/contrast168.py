"""Observed-peak evidence relative to competing identities from the same masked query."""
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
import ctypes
import numpy as np
from rdkit import Chem, DataStructs
from rdkit.Chem import rdFingerprintGenerator, rdMolDescriptors
from common162 import PROTON
from graph162 import addr,ptr
from tree162 import subsets

HERE=Path(__file__).resolve().parent
COLUMNS=('peak','single_cut','nested','hard_rival','recurrent','unique','chance_corrected','median_condition')
NATIVE=ctypes.CDLL(str(HERE/'evidence.so'))
NATIVE.support.argtypes=[ctypes.c_int,ptr,ctypes.c_uint64,ctypes.c_int,ctypes.c_int,ptr,ctypes.c_double,ctypes.c_double,ptr]
NATIVE.support.restype=None
GEN=rdFingerprintGenerator.GetMorganGenerator(radius=2,fpSize=1024)
WATER_COUNT={'[M-H2O+H]+':1,'[M-H2O-H]-':1,'[M-2H2O+H]+':2}
METALS={'[M+NA]+':22.989218,'[M+K]+':38.963158,'[M+CL]-':34.969401}

@dataclass
class Scan:
    mz: np.ndarray
    weight: np.ndarray
    parent: float
    adduct: str
    sign: int
    energy: tuple

def observations(rows):
    best={}
    for r in rows:
        precursor=r.get('precursor_mz')
        if precursor is None or not np.isfinite(precursor):continue
        ad=(r.get('adduct') or '').upper()
        if not ad:continue
        sign=1 if ad.endswith('+') else -1 if ad.endswith('-') else 0
        if not sign:continue
        m=np.asarray(r['ms2_mzs'],dtype=float);w=np.asarray(r['ms2_normalized_intensities'],dtype=float)
        keep=(m>20)&(m<precursor-.50)&(w>0)&np.isfinite(m)&np.isfinite(w)
        m,w=m[keep],w[keep]
        if len(m)<2:continue
        order=np.lexsort((m,-w));peaks=[]
        floor=.0025*w[order[0]]
        for j in order:
            if w[j]<floor or len(peaks)>=28:break
            # Discard an apparent isotopic satellite of a stronger monoisotopic product.
            if any(abs(m[j]-m[i]-1.003355)<max(.004,16.e-6*m[j]) or abs(m[j]-m[i])<.003 for i in peaks):continue
            peaks.append(int(j))
        if len(peaks)<2:continue
        peaks.sort(key=lambda i:m[i]);mz=np.ascontiguousarray(m[peaks],dtype='f4')
        wt=np.sqrt(w[peaks]);wt/=wt.sum();energy=tuple(sorted(r.get('collision_energy_ev') or []))
        s=Scan(mz,wt,float(precursor),ad,sign,energy)
        condition=(ad,energy);quality=(len(mz),-np.max(wt))
        if condition not in best or quality>best[condition][0]:best[condition]=(quality,s)
    return [best[c][1] for c in sorted(best)]

@lru_cache(10000)
def chemistry(sm):
    mol=Chem.MolFromSmiles(str(sm))
    if mol is None:raise ValueError('Unparseable proposal structure')
    oxy=sum(1<<a.GetIdx() for a in mol.GetAtoms() if a.GetAtomicNum()==8 and a.GetIdx()<63)
    return (oxy,rdMolDescriptors.CalcExactMolWt(mol),rdMolDescriptors.CalcMolFormula(mol,separateIsotopes=True),GEN.GetFingerprint(mol))

def raw_support(scans,smiles):
    sizes=[len(s.mz) for s in scans]
    out=np.empty((len(smiles),sum(sizes),5),'f4')
    for i,s in enumerate(smiles):
        f=subsets(str(s));oxy=chemistry(str(s))[0];j=0
        for scan,k in zip(scans,sizes):
            proton=scan.sign*PROTON
            NATIVE.support(len(f),addr(f),oxy,WATER_COUNT.get(scan.adduct,0),k,addr(scan.mz),proton,
                           METALS.get(scan.adduct,proton),addr(out[i,j:j+k]))
            j+=k
    return out

def rival_context(values,smiles):
    """Average support conditional on mass/formula, plus up to eight high-similarity rivals."""
    n=len(smiles)
    if n<=1:return values.copy(),values.copy()
    props=[chemistry(str(s)) for s in smiles]
    masses=np.asarray([p[1] for p in props]);forms=np.asarray([p[2] for p in props])
    fps=[p[3] for p in props];order=np.argsort(masses,kind='stable');ordered=masses[order]
    flat=values.reshape(n,-1)
    prefix=np.concatenate((np.zeros((1,flat.shape[1])),np.cumsum(flat[order],axis=0,dtype='f8')))
    tolerance=np.maximum(.005,masses*.000016)
    low=np.searchsorted(ordered,masses-tolerance);high=np.searchsorted(ordered,masses+tolerance,side='right')
    global_other=(flat.sum(0)-flat)/(n-1)
    mass_mean=(prefix[high]-prefix[low]-flat+4*global_other)/(high-low-1+4)[:,None]
    ref=np.empty_like(flat);near=np.empty_like(flat)
    for form in np.unique(forms):
        ix=np.flatnonzero(forms==form)
        ref[ix]=(flat[ix].sum(0)-flat[ix]+4*mass_mean[ix])/(len(ix)-1+4)
        for i in ix:
            rivals=ix[ix!=i]
            if len(rivals)<3:
                close=order[low[i]:high[i]]
                rivals=close[close!=i]
            if not len(rivals):
                near[i]=ref[i];continue
            sim=np.array(DataStructs.BulkTanimotoSimilarity(fps[i],[fps[j] for j in rivals]))
            # Retain all exact ties at the eighth neighbor for candidate-order invariance.
            cutoff=np.partition(sim,-8)[-8] if len(sim)>8 else 0.
            use=sim>=cutoff
            weights=sim[use]**2
            near[i]=(weights@flat[rivals[use]]+2*ref[i])/(weights.sum()+2)
    return ref.reshape(values.shape),near.reshape(values.shape)

def recurrence(scan,others):
    repeat=np.zeros(len(scan.mz));n=0
    for other in others:
        if other.adduct!=scan.adduct or other.energy==scan.energy:continue
        matches=np.abs(scan.mz[:,None]-other.mz[None,:])<=np.maximum(.005,scan.mz*20e-6)[:,None]
        repeat+=matches.any(1);n+=1
    return (1+repeat)/(1+n)

def aggregate(scans,raw,smiles):
    n=len(smiles)
    if not scans or not n:return np.zeros((n,len(COLUMNS)),'f4'),np.zeros(n,'f4')
    # LOO comparisons cannot give a candidate credit for its own support frequency.
    background,nearest=rival_context(raw,smiles)
    log_ratio=np.log((.1+raw)/(.1+background))
    against_near=np.log((.1+raw[:,:,0])/(.1+nearest[:,:,0]))
    offset=.5*(log_ratio[:,:,3]+log_ratio[:,:,4]);corrected=log_ratio[:,:,0]-offset
    aggregates=[];j=0
    for scan in scans:
        ix=slice(j,j+len(scan.mz));j=ix.stop;w=scan.weight
        wr=w*recurrence(scan,scans);wr/=wr.sum()
        # Same observed spectrum for all competitors; distinguish uncommon assignments within the slate.
        rare=np.clip(-np.log((1+(raw[:,ix,0]>.15).sum(0))/(n+1)),0,4)
        unique=w*rare
        unique=unique/unique.sum() if unique.sum() else w
        aggregates.append(np.column_stack((log_ratio[:,ix,0]@w,log_ratio[:,ix,1]@w,log_ratio[:,ix,2]@w,
                         (against_near[:,ix]-offset[:,ix])@w,corrected[:,ix]@wr,corrected[:,ix]@unique,
                         corrected[:,ix]@w)))
    results=np.stack(aggregates)
    x=np.column_stack((results.mean(0),np.median(results[:,:,6],axis=0))).astype('f4')
    # Combine evidence at the three levels of a product assignment, a nearby structural rival and a nested pair.
    score=(x[:,2]+x[:,3]+x[:,4])/3
    return x,score

def score_slate(rows,ordered_smiles):
    scans=observations(rows)
    return aggregate(scans,raw_support(scans,ordered_smiles),ordered_smiles)
