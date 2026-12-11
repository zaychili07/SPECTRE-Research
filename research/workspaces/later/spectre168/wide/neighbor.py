"""Forward retrieval from measured product/loss neighbors to putative molecular structures."""
import ctypes
from functools import lru_cache

import numpy as np
from scipy import sparse
from reference import HERE, ADDUCTS, MASS, peaks
from spectra156 import energy
import run as rt

BINS = 32000
def matrix(mz,wt,offset=None):
    seq,col=np.nonzero(wt)
    mass=mz[seq,col] if offset is None else offset[seq]-mz[seq,col]
    ok=(mass>5)&(mass<(BINS-2)/20)
    seq=seq[ok];col=col[ok];pos=mass[ok]*20
    x=pos.astype('i4');f=(pos-x).astype('f4')
    v=np.sqrt(wt[seq,col]).astype('f4')
    out=sparse.csr_matrix((np.r_[v*(1-f),v*f], (np.tile(seq,2),np.r_[x,x+1])),
                          shape=(len(mz),BINS),dtype='f4')
    out.eliminate_zeros()
    return out

def normalized(x,idf):
    x=x.multiply(idf).tocsr()
    norm=np.sqrt(np.asarray(x.multiply(x).sum(1)).ravel()).clip(1e-8)
    return x.multiply((1/norm)[:,None]).tocsr()

class Reference:
    def __init__(self):
        with np.load(HERE/'bank.npz') as z:
            self.fp=z['fp'];self.group=z['group'];self.ad=z['ad'];self.e=z['energy']
            mz,wt,prec=z['mz'],z['wt'],z['prec']
        self.pol=np.array([a.endswith('+') for a in ADDUCTS])[self.ad]
        neutral=prec-np.array([MASS[a] for a in ADDUCTS],dtype='f4')[self.ad]
        self.channels=[]
        for offset in (None,prec,neutral):
            m=matrix(mz,wt,offset)
            freq=np.bincount(m.indices,minlength=BINS)
            idf=np.sqrt(np.log1p(len(mz)/(5+freq))).astype('f4')
            self.channels.append((normalized(m,idf).tocsc(),idf))
        molecule_fp=np.unpackbits(self.fp,axis=1,bitorder='little')
        self.prior=molecule_fp.mean(0)
        self.bits=molecule_fp
        self.num_groups=len(self.fp)

    def donors(self, rows):
        total=np.zeros(self.num_groups)
        total_exact=np.zeros_like(total)
        used=0; nwater=0
        for r in rows:
            ad=str(r.get('adduct') or '').upper()
            if ad not in ADDUCTS:continue
            p=float(r['precursor_mz']);m,w=peaks(r['ms2_mzs'],r['ms2_normalized_intensities'],p)
            if not len(m):continue
            w=(w/w.max()).astype('f4');m=m.astype('f4')
            components=[]
            for offset,(x,idf) in zip((None,[p],[p-MASS[ad]]),self.channels):
                q=normalized(matrix(m[None,:],w[None,:],None if offset is None else np.array(offset)),idf)
                components.append((x@q.T).toarray().ravel())
            prod,loss,neutral=components
            combined=.48*prod+.32*np.maximum(loss,neutral)+.20*np.sqrt(prod*np.maximum(loss,neutral))
            same=self.ad==ADDUCTS.index(ad)
            allowed=self.pol==ad.endswith('+')
            e=energy(r)
            factor=np.where((e<0)|(self.e<0),1.,.82+.18*np.exp(-np.abs(self.e-e)/25.))
            vals=combined*factor
            g=np.zeros_like(total);np.maximum.at(g,self.group,np.where(allowed,vals,0))
            exact=np.zeros_like(total);np.maximum.at(exact,self.group,np.where(same,vals,0))
            total+=g;total_exact+=exact;used+=1;nwater+=int('H2O' in ad)
        if not used: return np.array([],int),np.array([]),np.zeros(1024),0.
        total/=used;total_exact/=used
        # Each spectrum contributes once per donor structure, even if a donor has many replicate scans.
        def distribution(v, k):
            ix=np.argsort(-v,kind='stable')[:k]
            ix=ix[v[ix]>.025]
            weight=np.exp((v[ix]-v[ix].max())/.055) if len(ix) else np.array([])
            if len(ix):weight/=weight.sum()
            return ix,weight
        g,w=distribution(total,40);h,v=distribution(total_exact,24)
        alpha=(.40 if nwater else .25) if len(h) else 0.
        weights=np.zeros_like(total);weights[g]+=(1-alpha)*w;weights[h]+=alpha*v
        keep=np.flatnonzero(weights)
        if not len(keep):return keep,weights[keep],np.zeros(1024),0.
        local=weights[keep]@self.bits[keep]
        # A globally rare structural bit receives evidence when enriched in spectrally related references.
        post=.78*local+.22*self.prior
        def logit(x):return np.log((x+.01)/(1.01-x))
        return keep,weights[keep],logit(post)-logit(self.prior),float(total.max())

@lru_cache(1)
def native():
    func=ctypes.CDLL(str(HERE/'near.so')).local_matches
    func.argtypes=[ctypes.c_void_p]*3+[ctypes.c_int,ctypes.c_int,ctypes.c_void_p,ctypes.c_void_p]
    func.restype=None
    return func

def evidence(fp,reference,donors):
    ix,w,logodds,strength=donors
    fp=np.ascontiguousarray(fp,dtype='u1')
    if not len(ix):return np.zeros((len(fp),3))
    near=np.ascontiguousarray(reference.fp[ix]);weights=np.ascontiguousarray(w,dtype='f4')
    avg=np.zeros(len(fp),'f4');best=avg.copy()
    native()(fp.ctypes.data,near.ctypes.data,weights.ctypes.data,len(fp),len(ix),avg.ctypes.data,best.ctypes.data)
    likelihood=rt.bit_score(fp,logodds)
    return np.column_stack([avg,best,likelihood])
