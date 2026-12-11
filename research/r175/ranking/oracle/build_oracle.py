"""Extract masked candidate structural evidence for each measured-assistance ablation."""
import argparse
from collections import Counter,defaultdict
import gzip,hashlib,json,sys
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent
ARMS=['copy','R171','R171_offline','R174_ordinary_adapter','R174','R174_read40','confirmed_emitted','true_heights','true_centers',
      'parent_roster','expanded_roster','measured','measured_read40','measured_flat','measured_shuffled']


def clean40(row,Scan):
    m=np.asarray(row['ms2_mzs'],float); w=np.asarray(row['ms2_normalized_intensities'],float)
    limit=row['precursor_mz']; use=np.isfinite(m)&np.isfinite(w)&(m>20)&(m<limit-.5)&(w>0)
    m,w=m[use],w[use]
    if len(m)<2:return []
    order=np.lexsort((m,-w)); kept=[]
    for j in order:
        if w[j]<.0025*w[order[0]] or len(kept)>=40:break
        if any(abs(m[j]-m[k]-1.003355)<max(.004,16e-6*m[j]) or abs(m[j]-m[k])<.003 for k in kept):continue
        kept.append(int(j))
    if len(kept)<2:return []
    ix=np.array(sorted(kept,key=lambda j:m[j]));h=np.sqrt(w[ix]);h/=h.sum()
    return [Scan(np.ascontiguousarray(m[ix],dtype='f4'),h,limit,'[M+H]+',1,tuple(sorted(row['collision_energy_ev'])))]


def main(project,package):
    sys.path.insert(0,str(package))
    from study import load_rows,parents,designs,components,get_lock,output
    from metrics173 import measured_assignment
    from translate171 import H2O,safe_peaks
    from grade import load_inputs
    from features import LIB,bridge_fragments
    from contrast168 import Scan,observations
    from common162 import PROTON
    from rdkit import RDLogger
    RDLogger.DisableLog('rdApp.*')
    slates,folds,groups=load_inputs()
    details=json.loads((project/'spectre171/duels/donor_details.json').read_text())
    refs={r['key']:r for r in details}
    hs=load_rows('historical'); by=defaultdict(list)
    gaps=np.array(json.loads((package/'results/gaps.json').read_text()))
    base=parents()
    policy,_,heads=get_lock()
    unmerged=[]
    for row in hs:
        rm,rw=row['raw_wet'][0];m,w=safe_peaks(rm,rw,row['wet_prec'])
        unmerged.append(dict(row,wm=m,ww=w))
    served={}
    for rr,cc in zip(unmerged,components(unmerged,base,gaps,heads),strict=True):
        served[rr['key'],rr['program']]=output(cc,rr['wet_prec'],policy)
    for r,cell in zip(hs,designs(hs,base,gaps),strict=True):by[r['key']].append((r,cell))
    comp=json.load(gzip.open(package/'results/historical_spectra.json.gz'))
    spec={(d['key'],d['program'],d['arm']):d for d in comp}
    (HERE/'data').mkdir(exist_ok=True)
    index={}
    for n,key in enumerate(sorted(by)):
        ref=refs[key];slate=slates[key];sm=slate['sm'];precisions=Counter()
        per=defaultdict(list)
        for r,c in by[key]:
            program=r['program'];raw,dry=groups[key][(r['instrument'],program)]
            ym=np.asarray(dry['ms2_mzs'],float); y=np.asarray(dry['ms2_normalized_intensities'],float)
            y/=y.max()
            def coord(m,h,prec):
                return dict(dry,precursor_mz=prec,ms2_mzs=np.asarray(m).tolist(),ms2_normalized_intensities=np.asarray(h).tolist())
            pred_prec=raw['precursor_mz']+H2O
            copy,=base[r['fold']].predict([raw],'copy');rows={'copy':copy}
            for arm in ('R171','R174'):
                d=spec[(key,program,arm)]
                rows['R171_offline' if arm=='R171' else arm]=coord(d['mz'],d['height'],pred_prec)
            rows['R171'],=base[r['fold']].predict([raw])
            rm,rh=served[key,program];rows['R174_ordinary_adapter']=coord(rm,rh,pred_prec)
            pm=np.array(rows['R174']['ms2_mzs']);p=np.array(rows['R174']['ms2_normalized_intensities'])
            matched,_=measured_assignment(pm,p,ym,y); keep=matched>=0; ix=matched[keep]
            rows.update(R174_read40=rows['R174'],confirmed_emitted=coord(pm[keep],p[keep],pred_prec),
                true_heights=coord(pm[keep],y[ix],pred_prec),true_centers=coord(ym[ix],y[ix],dry['precursor_mz']))
            for arm,masses in [('parent_roster',c['old']),('expanded_roster',c['m'])]:
                selected=(abs(ym[:,None]-masses)<=.018).any(axis=1)
                rows[arm]=coord(ym[selected],y[selected],dry['precursor_mz'])
            seed=int.from_bytes(hashlib.sha256((key+'|'+program+'|175').encode()).digest()[:8],'big')
            rows.update(measured=dry,measured_read40=dry,measured_flat=coord(ym,np.ones(len(y)),dry['precursor_mz']),
                        measured_shuffled=coord(ym,np.random.default_rng(seed).permutation(y),dry['precursor_mz']))
            for arm in ARMS:
                scans=clean40(rows[arm],Scan) if arm.endswith('read40') else observations([rows[arm]])
                per[arm].extend(scans)
        mass=np.unique(np.concatenate([s.mz for a in ARMS for s in per[a]])).astype('f4')
        support=np.empty((len(sm),len(mass),3),'f4');forms=[]
        for j,ss in enumerate(sm):
            frag,oxy,form=bridge_fragments(str(ss));forms.append(form)
            LIB.matches(len(frag),frag.ctypes.data,oxy,len(mass),mass.ctypes.data,PROTON,PROTON,support[j].ctypes.data)
        gf=(support.sum(0)-support)/max(1,len(sm)-1);ref_freq=np.empty_like(support);forms=np.array(forms)
        for f in np.unique(forms):
            ix=np.flatnonzero(forms==f);ref_freq[ix]=(support[ix].sum(0)-support[ix]+8*gf[ix])/(len(ix)-1+8)
        matrix=(support[:,:,1]-.5*(support[:,:,0]+support[:,:,2]))*np.minimum(-np.log(np.maximum(.015,ref_freq[:,:,1])),4.)
        weights=np.zeros((len(mass),len(ARMS)))
        for j,arm in enumerate(ARMS):
            for s in per[arm]:weights[np.searchsorted(mass,s.mz),j]+=s.weight/len(per[arm])
        num_scans=[len(per[a]) for a in ARMS];num_peaks=[sum(len(s.mz) for s in per[a]) for a in ARMS]
        np.savez_compressed(HERE/'data'/(key+'.npz'),mass=mass,matrix=matrix,weights=weights)
        index[key]=dict(truth=int(ref['truth_index']),hard_rival=int(ref['parent_rival_index']),inserted=ref['truth_inserted'],
            scaffold=by[key][0][0]['scaffold'],scans=num_scans,read_peaks=num_peaks,raw_n=ref['raw_cids'],candidates=len(sm),
            native={a:ref['arms'][old] for a,old in [('copy','copy'),('R171','translated'),('measured','actual_intact')]})
        if (n+1)%48==0:print('extracted',n+1,flush=True)
    source_paths=[project/'spectre171/duels/catalog.json.gz',project/'spectre171/duels/donor_details.json',
        project/'spectre168/pools/broad/features.py',project/'spectre168/contrast/contrast168.py',package/'results/historical_spectra.json.gz']
    meta=dict(arms=ARMS,donors=index,sources={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in source_paths})
    (HERE/'index.json').write_text(json.dumps(meta,separators=(',',':')))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('project',type=Path);p.add_argument('package',type=Path);a=p.parse_args();main(a.project,a.package)
