"""Use the same single-acquisition peak preparation during evaluation and inference."""
from pathlib import Path
import numpy as np


def singleton(mass,height,precursor):
    from translate171 import consensus,safe_peaks
    m=np.asarray(mass,dtype='f8');w=np.asarray(height,dtype='f8')
    if m.shape!=w.shape or m.ndim!=1:raise ValueError('Inconsistent peak arrays')
    use=np.isfinite(m)&np.isfinite(w)&(m>10)&(m<precursor-1.51)&(w>0)
    m,w=m[use],w[use]
    if m.size==0:return m,w
    strongest=np.argsort(-w,kind='stable')[:40]
    ordered=strongest[np.argsort(m[strongest],kind='stable')]
    center,area=consensus([m[ordered]],[w[ordered]])
    return safe_peaks(center,area,precursor)
