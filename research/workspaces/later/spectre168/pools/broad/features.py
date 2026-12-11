"""One-cut structural evidence inferred from measured peaks before broad catalog pruning."""
from functools import lru_cache
from pathlib import Path
import ctypes
import numpy as np
from rdkit import Chem
from rdkit.Chem import rdMolDescriptors
from contrast168 import observations,recurrence,METALS,WATER_COUNT
from common162 import PROTON,H

HERE=Path(__file__).resolve().parent
ATOM=np.dtype([('mass','<f8'),('oxygen','<i4'),('hydroxyl','<i4')])
LIB=ctypes.CDLL(str(HERE/'bridge.so')); ptr=ctypes.c_void_p; num=ctypes.c_int; dbl=ctypes.c_double
LIB.bridges.argtypes=[num,num,ptr,ptr,ptr];LIB.bridges.restype=num
LIB.matches.argtypes=[num,ptr,num,num,ptr,dbl,dbl,ptr];LIB.matches.restype=None
TABLE=Chem.GetPeriodicTable()
COLUMNS=('relative','rare','recurrent','explained','diagnostic_peaks','background')


@lru_cache(64)
def isotope(z,isotope):
    return TABLE.GetMassForIsotope(z,isotope) if isotope else TABLE.GetMostCommonIsotopeMass(z)


@lru_cache(12000)
def bridge_fragments(sm):
    m=Chem.MolFromSmiles(sm)
    if m is None:raise ValueError('Unparseable organizer-eligible structure')
    atoms=np.empty(m.GetNumAtoms(),dtype=ATOM)
    for a in m.GetAtoms():
        z=a.GetAtomicNum();hs=a.GetTotalNumHs()
        atoms[a.GetIdx()] = (isotope(z,a.GetIsotope())+H*hs,int(z==8),int(z==8 and hs>0))
    edges=np.asarray([(b.GetBeginAtomIdx(),b.GetEndAtomIdx(),b.GetBondType()==Chem.BondType.SINGLE and not b.IsInRing())
                      for b in m.GetBonds()],dtype='i4').reshape(-1,3)
    fragments=np.empty(len(edges)*2,dtype=ATOM)
    n=LIB.bridges(len(atoms),len(edges),atoms.ctypes.data,edges.ctypes.data,fragments.ctypes.data)
    return fragments[:n].copy(),int(atoms['oxygen'].sum()),rdMolDescriptors.CalcMolFormula(m,separateIsotopes=True)


def score_slate(rows,smiles):
    scans=observations(rows);n=len(smiles)
    if not scans or not n:return np.zeros((n,len(COLUMNS)),'f4')
    pieces=[len(s.mz) for s in scans]; offsets=np.r_[0,np.cumsum(pieces)]
    support=np.empty((n,sum(pieces),3),'f4');forms=[]
    for i,s in enumerate(smiles):
        frag,oxy,form=bridge_fragments(str(s));forms.append(form)
        for t,scan in enumerate(scans):
            v=support[i,offsets[t]:offsets[t+1]];p=scan.sign*PROTON
            LIB.matches(len(frag),frag.ctypes.data,oxy-WATER_COUNT.get(scan.adduct,0),len(scan.mz),scan.mz.ctypes.data,
                        p,METALS.get(scan.adduct,p),v.ctypes.data)
    form=np.asarray(forms);global_freq=(support.sum(0)-support)/max(1,n-1)
    ref=np.empty_like(support)
    for name in np.unique(form):
        ix=np.flatnonzero(form==name)
        ref[ix]=(support[ix].sum(0)-support[ix]+8*global_freq[ix])/(len(ix)-1+8)
    contrast=np.log((.1+support)/(.1+ref))
    c=contrast[:,:,1]-.5*(contrast[:,:,0]+contrast[:,:,2])
    hits=support[:,:,1];net=hits-.5*(support[:,:,0]+support[:,:,2]);freq=ref[:,:,1]
    parts=[]
    for t,scan in enumerate(scans):
        sl=slice(offsets[t],offsets[t+1]);w=scan.weight;wr=w*recurrence(scan,scans);wr/=wr.sum()
        rarity=np.minimum(-np.log(np.maximum(.015,freq[:,sl])),4.)
        isolated=(hits[:,sl]>.45)&(net[:,sl]>.35)&(freq[:,sl]<.15)
        parts.append(np.column_stack([c[:,sl]@w,(net[:,sl]*rarity)@w,c[:,sl]@wr,hits[:,sl]@w,
                                      isolated.sum(1),freq[:,sl]@w]))
    return np.mean(parts,axis=0).astype('f4')
