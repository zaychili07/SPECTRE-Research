"""Compare the entire spectrum to one coherent, mass-conserving dehydrated precursor hypothesis."""
from functools import lru_cache
from importlib.util import spec_from_file_location, module_from_spec
from pathlib import Path

import numpy as np
from rdkit import Chem
from rdkit.Chem import rdChemReactions, rdMolDescriptors, rdFingerprintGenerator
from common162 import BASE, PROTON
from feature import lib, addr, subsets
from positive_kernel import prepare
from spectra156 import prepare as peak_arrays

HERE = Path(__file__).resolve().parent
WATER = {'[M-H2O+H]+':1, '[M-H2O-H]-':1, '[M-2H2O+H]+':2}
H2O = 18.010564684
NAMES = ('old_graph','unshifted_graph','original_forward','mass_conserving_product','log_hypotheses',
         'coherent_product_graph_gain','coherent_product_forward_gain','new_peak_coverage',
         'site_averaged_graph_gain','site_averaged_forward_gain')
RULES = [
    '[O;H1;+0]-[C;X4:1]-[C;X4;!H0:2]>>[C:1]=[C:2]',
    '[O;H1;+0]-[C;X3:1](=[O:3])-[C;X4;!H0:2]>>[O:3]=[C:1]=[C:2]',
    '[N;H2;D1;+0:1]-[C:2]=[O]>>[N;H0:1]#[C:2]',
    '[O;H1;+0]-[N:1]=[C;H1:2]>>[N;H0:1]#[C;H0:2]',
]
REACTIONS = [rdChemReactions.ReactionFromSmarts(rule) for rule in RULES]
ACID = Chem.MolFromSmarts('[O;H1;+0]-[C;X3](=[O])')
NUCLEOPHILE = Chem.MolFromSmarts('[$([N;X3;!H0;+0;!$(N-C=O)]),$([O;H1;+0;!$(O-C=O)])]')
MORGAN = rdFingerprintGenerator.GetMorganGenerator(radius=2, fpSize=1024)

def load_module(name,path):
    spec=spec_from_file_location(name,path)
    module=module_from_spec(spec);spec.loader.exec_module(module)
    return module

FWD=load_module('r168_dehydration_frozen_forward',BASE/'spectre166/forward/model.py')

@lru_cache(2)
def model(pol):
    with np.load(BASE/f'spectre167/projection/model{pol}.npz') as z:
        return z['w'],z['ymean']

@lru_cache(25000)
def bits(s):
    m=Chem.MolFromSmiles(s)
    if m is None:return np.zeros(1024,'f4')
    fp=MORGAN.GetFingerprintAsNumPy(m).astype('f4')
    return fp/np.sqrt(1+fp.sum())

def accept(product, parent_mass, charge):
    try:
        Chem.SanitizeMol(product)
        if Chem.GetFormalCharge(product)!=charge or abs(rdMolDescriptors.CalcExactMolWt(product)-parent_mass+H2O)>1e-5:
            return None
        Chem.RemoveStereochemistry(product)
        s=Chem.MolToSmiles(product,isomericSmiles=True)
        return s if '.' not in s else None
    except (RuntimeError,ValueError):
        return None

@lru_cache(25000)
def single_loss(s):
    m=Chem.MolFromSmiles(s)
    if m is None or '.' in s or m.GetNumAtoms()>63:return ()
    Chem.RemoveStereochemistry(m)
    parent_mass=rdMolDescriptors.CalcExactMolWt(m);charge=Chem.GetFormalCharge(m);sm=set()
    for rx in REACTIONS:
        for product, in rx.RunReactants((m,),maxProducts=32):
            out=accept(product,parent_mass,charge)
            if out:sm.add(out)
    for oxygen,carbon,_ in m.GetSubstructMatches(ACID):
        for (hetero,) in m.GetSubstructMatches(NUCLEOPHILE):
            if hetero==oxygen or len(Chem.GetShortestPath(m,carbon,hetero)) not in (5,6):
                continue
            product=Chem.RWMol(m)
            a=product.GetAtomWithIdx(hetero)
            if a.GetNumExplicitHs():a.SetNumExplicitHs(a.GetNumExplicitHs()-1)
            product.AddBond(carbon,hetero,Chem.BondType.SINGLE)
            product.RemoveAtom(oxygen)
            out=accept(product.GetMol(),parent_mass,charge)
            if out:sm.add(out)
    return tuple(sorted(sm)[:16])

@lru_cache(25000)
def products(s,lost):
    first=single_loss(s)
    if lost==1:return first
    return tuple(sorted({p for t in first for p in single_loss(t)})[:16])

def forward_query(rows):
    vectors=[]
    for r in rows:
        p=int(r['adduct'].endswith('+'));fw=FWD.weights(p)
        m,v=peak_arrays(r)
        if not len(m):continue
        ys=FWD.spectra(m[None,:],v[None,:],np.array([r['precursor_mz']]))
        pieces=[]
        for j,y in enumerate(ys):
            col=y[:,fw['cols'+str(j)]].toarray().ravel()
            col=col*np.sqrt(np.clip(np.log(1/np.maximum(fw['freq'+str(j)],.002)),1,5))
            pieces.append(col/max(np.linalg.norm(col),1e-8))
        y=np.concatenate(pieces);w,mu=model(p)
        if np.any(y):vectors.append(w@(y-mu))
    return np.mean(vectors,axis=0) if vectors else np.zeros(1024,'f4')

def measurements(rows):
    masses=[]; weights=[];polarities=[]
    for r in rows:
        peak=prepare(r)
        if peak is None:continue
        m,v,_=peak
        if len(m)<2:continue
        masses.extend(m);weights.extend(v/v.sum());polarities.extend([1 if r['adduct'].endswith('+') else -1]*len(m))
    m,w,p=np.asarray(masses),np.asarray(weights),np.asarray(polarities)
    if len(w):w=w/w.sum()
    return m,w,p

def graph(sm,m,p):
    fr=subsets(sm);quality=np.zeros((len(m),2),'f4')
    for polarity in np.unique(p):
        idx=np.flatnonzero(p==polarity)
        # Nearby off-mass windows estimate chance matches for this candidate and local mass density.
        observed=np.concatenate([m[idx],m[idx]-.043,m[idx]+.043])
        order=np.argsort(observed,kind='stable');mz=np.ascontiguousarray(observed[order],'f4')
        out=np.empty((len(mz),4),'f4')
        lib.match(len(fr),addr(fr),len(mz),addr(mz),float(polarity)*PROTON,float(polarity)*PROTON,addr(out))
        original=np.zeros_like(out);original[order]=out
        matched,below,above=np.split(original[:,[0,2]],3)
        quality[idx]=matched-.5*(below+above)
    return quality

def features(rows,smiles):
    """Return candidate-aligned raw evidence; the declared adduct selects active measurements."""
    out=np.zeros((len(smiles),len(NAMES)),'f4')
    groups={n:[r for r in rows if WATER.get(r.get('adduct'))==n] for n in (1,2)}
    usable=0
    for lost,active in groups.items():
        if not active:continue
        m,weights,p=measurements(active)
        if not len(m):continue
        fwd=forward_query(active); cache={}
        def evidence(s):
            if s not in cache:
                g=graph(s,m,p)
                cache[s]=(g,weights@g,float(bits(s)@fwd))
            return cache[s]
        for i,s in enumerate(map(str,smiles)):
            g,values,forward=evidence(s);out[i,:3]+=[values[0],values[1],forward]
            forms=products(s,lost)
            if not forms:continue
            E=[evidence(t) for t in forms]
            direct=np.array([v[1] for _,v,_ in E]);affinity=np.array([v for _,_,v in E])
            # A single site hypothesis must explain the whole ion series.
            ix=int(direct.argmax())
            new=weights@np.maximum(E[ix][0][:,1]-g[:,0],0)
            out[i,3:]+=[1.,np.log1p(len(E)),direct[ix]-values[1],affinity.max()-forward,
                         new,direct.mean()-values[1],affinity.mean()-forward]
        usable+=1
    return out/max(1,usable)

def score(rows,smiles):
    X=features(rows,smiles)
    with np.load(HERE/'weights.npz') as z:return (X/z['scale'])@z['coef']
