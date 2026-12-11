"""Attribute the frozen physical score difference for two candidates to measured ions."""
import argparse,json
from pathlib import Path
import numpy as np
from common162 import cases,save,sha
from contrast168 import observations,raw_support,rival_context,recurrence,aggregate


def compare(rows, ordered_smiles, left, right, raw=None):
    scans=observations(rows)
    if raw is None:raw=raw_support(scans,ordered_smiles)
    reference,neighbors=rival_context(raw,ordered_smiles)
    ratio=np.log((.1+raw)/(.1+reference))
    near=np.log((.1+raw[:,:,0])/(.1+neighbors[:,:,0]))
    sideband=.5*(ratio[:,:,3]+ratio[:,:,4])
    corrected=ratio[:,:,0]-sideband
    parts=[];start=0;scale=1/(3*max(len(scans),1))
    for s in scans:
        stop=start+len(s.mz);ix=slice(start,stop);w=s.weight
        wr=w*recurrence(s,scans);wr/=wr.sum()
        nested=(ratio[left,ix,2]-ratio[right,ix,2])*w*scale
        local=((near[left,ix]-sideband[left,ix])-(near[right,ix]-sideband[right,ix]))*w*scale
        recurrent=(corrected[left,ix]-corrected[right,ix])*wr*scale
        for k,m in enumerate(s.mz):
            j=start+k
            parts.append(dict(adduct=s.adduct,energy_eV=list(s.energy),observed_mz=float(m),intensity_weight=float(w[k]),
                          nested_delta=float(nested[k]),rival_delta=float(local[k]),recurrence_delta=float(recurrent[k]),
                          margin_contribution=float(nested[k]+local[k]+recurrent[k]),
                          left_fragment_support=float(raw[left,j,0]),right_fragment_support=float(raw[right,j,0])))
        start=stop
    _,score=aggregate(scans,raw,ordered_smiles)
    total=sum(v['margin_contribution'] for v in parts)
    direct=float(score[left]-score[right])
    if abs(total-direct)>2e-5:raise ArithmeticError('Per-ion contributions do not reproduce the physical margin')
    return dict(left_row=left,right_row=right,margin=direct,reconstructed=total,
                interpretation='Candidate log-support contrasts. Positive favors the left candidate. Nested structures are graph hypotheses.',
                measured_ions=sorted(parts,key=lambda v:-abs(v['margin_contribution'])))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--mask',required=True,type=Path);p.add_argument('--pool',type=Path,required=True)
    p.add_argument('--case',required=True);p.add_argument('--left',type=int,required=True);p.add_argument('--right',type=int,required=True)
    p.add_argument('--out',required=True,type=Path);args=p.parse_args()
    file=args.pool/(args.case+'.npz')
    with np.load(file) as z:sm=z['sm']
    result=compare(cases(args.mask)[args.case],sm,args.left,args.right)
    save(args.out,dict(case=args.case,mask_sha=sha(args.mask),pool_sha=sha(file),**result))
