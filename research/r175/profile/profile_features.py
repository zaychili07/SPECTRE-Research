"""Spectral envelope features measurable in a single ordinary tandem scan."""
from collections import defaultdict
import numpy as np

NAMES=('precursor_fraction','low_product_fraction','high_product_fraction','mean_product_mass_ratio','top5_product_fraction','product_entropy')
ADDUCTS=('[M+H]+','[M-H]-','[M-H2O+H]+','[M-H2O-H]-','[M+Na]+','[M+K]+','[M+Cl]-','[M+CH2O2-H]-')


def signature(r):
    e=r.get('collision_energy_ev')
    if not e or r['adduct'] not in ADDUCTS:return None
    prog='|'.join(format(float(x),'.6g') for x in e)
    if prog not in ('20','40','60','20|40|60'):return None
    if 'TIMSTOF' not in str(r.get('instrument_type') or '').upper().replace(' ',''):return None
    return r['adduct']+'@'+prog


def shape(row):
    p=float(row['precursor_mz']);m=np.asarray(row['ms2_mzs'],float);h=np.asarray(row['ms2_normalized_intensities'],float)
    if len(m)==0 or m.shape!=h.shape or p<=10:return None
    ok=np.isfinite(m)&np.isfinite(h)&(h>0)&(m>10)
    m=m[ok];h=h[ok]
    if not len(h):return None
    keep=h>=.01*h.max();m=m[keep];h=h[keep]
    surviving=h[abs(m-p)<=.018].sum()
    low=m<p-1.51;hm=h[low];mass=m[low]/p
    if not len(hm):return None
    total=hm.sum();w=hm/total
    def trans(v):return float(np.arcsin(np.sqrt(np.clip(v,0.,1.))))
    return [trans(surviving/(surviving+total)),trans(w[mass<.35].sum()),trans(w[mass>.70].sum()),
            float(w@mass),trans(np.sort(w)[-5:].sum()),float(-(w*np.log(w)).sum())]


def aggregate(rows):
    groups=defaultdict(list)
    for r in rows:
        k=signature(r)
        if not k:continue
        value=shape(r)
        if value is not None:groups[k].append(value)
    return {k:np.median(value,axis=0) for k,value in groups.items()}
