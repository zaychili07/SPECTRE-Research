"""Describe the R174-missing strong products, including a source-matched different-molecule control."""
import argparse,gzip,json,sys
from pathlib import Path
from collections import Counter,defaultdict
import numpy as np
from proposals import H2O,TOL,near,HERE,save,zipped


def main(base):
    sys.path.insert(0,str(base))
    from study import load_rows,parents,get_lock,designs,partition
    from vertices import raw_view,peer_index
    _,gaps,_=get_lock()
    rows=[r for r in load_rows('dev') if r['key']!='HVKAFWVJCVJLRM']
    ref=[r for r in load_rows('train') if partition(r)]
    bank={}
    for prog in {s['program'] for s in ref}:
        hit=[];loss=[];ids=[]
        for r in ref:
            if r['program']!=prog:continue
            m=r['dm'][r['dw']>=.5]
            hit.extend(m);loss.extend(r['dry_prec']-m);ids.extend([r['key']]*len(m))
        arrays=[]
        for vec in (np.array(hit),np.array(loss)):
            ix=np.argsort(vec);arrays.append((vec[ix],np.array(ids)[ix]))
        bank[prog]=arrays
    def donors(a,m):
        x,key=a;lo,hi=np.searchsorted(x,m-TOL),np.searchsorted(x,m+TOL,side='right')
        return set(key[lo:hi].tolist())
    own=peer_index(rows);views=[raw_view(r) for r in rows]
    by_key=defaultdict(dict)
    for j,r in enumerate(rows):by_key[r['key']][r['program']]=j
    data=[]
    for i,(r,c) in enumerate(zip(rows,designs(rows,parents(),gaps),strict=True)):
        m=r['dm'];y=r['dw'];missing=(~near(c['m'],m))&(y>=.5)
        others=own[i]
        prog={rows[j]['program'] for j in others}
        dz={}
        if prog:
            elig=[(k,pr) for k,pr in by_key.items() if set(pr)>=prog|{r['program']} and rows[pr[r['program']]]['scaffold']!=r['scaffold']
                   and all(abs(rows[pr[e]]['wet_prec']-rows[pr[r['program']]]['wet_prec'])<=TOL for e in prog)]
            if elig:
                ck,pr0=min(elig,key=lambda x:(abs(rows[x[1][r['program']]]['wet_prec']-r['wet_prec']),x[0]))
                dz=dict(key=ck,comp=[pr0[pr] for pr in sorted(prog)])
        index=bank[r['program']]
        for j in np.flatnonzero(missing):
            mass=float(m[j]);source=donors(index[0],mass);loss=donors(index[1],r['wet_prec']+H2O-mass)
            def window(arr,mass):return bool(np.any(abs(arr-mass)<=TOL))
            def wat(at,offset):return window(views[at][0],mass-offset)
            check=bool(others);wetdir=wat(i,0);wetshift=wat(i,H2O)
            sameflag=any(window(rows[k]['dm'],mass) for k in others)
            peerstrong=any(window(rows[k]['dm'][rows[k]['dw']>=.5],mass) for k in others)
            row=dict(key=r['key'],program=r['program'],mz=mass,height=float(y[j]),wet_prec=r['wet_prec'],
                derived_intact_prec=r['wet_prec']+H2O,inside_allowed=bool(10<mass<r['wet_prec']+H2O-1.51),
                wet_direct=wetdir,wet_plus_water=wetshift,wet_companion_direct=any(wat(k,0) for k in others),
                wet_companion_plus_water=any(wat(k,H2O) for k in others),
                any_wet_direct_or_shift=wetdir or wetshift or any(wat(k,0) or wat(k,H2O) for k in others),
                has_intact_peer=check,peer_any_intact=sameflag,peer_strong_intact=peerstrong,
                has_decoy=bool(dz),decoy_key=dz.get('key'),decoy_any_intact=any(window(rows[k]['dm'],mass) for k in dz.get('comp',[])),
                fitting_molecules_same_program_direct=len(source),fitting_molecules_same_program_shift=len(loss),
                fitting_molecules_either=len(source|loss))
            data.append(row)
    assert len(data)==173
    zipped(HERE/'missing_173.json.gz',data)
    counts={n:sum(bool(r[n]) for r in data) for n in ('inside_allowed','wet_direct','wet_plus_water','wet_companion_direct',
        'wet_companion_plus_water','any_wet_direct_or_shift','has_intact_peer','peer_any_intact','peer_strong_intact','has_decoy','decoy_any_intact')}
    common=[r for r in data if r['has_decoy']]
    counts.update(n=len(data),molecules=len({r['key'] for r in data}),acquisitions=len({(r['key'],r['program']) for r in data}),
        common_authentic_any=sum(r['peer_any_intact'] for r in common),common_comparator_any=sum(r['decoy_any_intact'] for r in common),
        zero_donor_support=sum(r['fitting_molecules_either']==0 for r in data),
        donor_support_counts={str(th):sum(r['fitting_molecules_either']>=th for r in data) for th in (1,2,3,5,10,20)},
        direct_donor_support=sum(r['fitting_molecules_same_program_direct']>0 for r in data),
        shift_donor_support=sum(r['fitting_molecules_same_program_shift']>0 for r in data),
        strong_in_own_intact_peer_but_no_wet_counterpart=sum(r['peer_strong_intact'] and not r['any_wet_direct_or_shift'] for r in data))
    print(counts,flush=True);save(HERE/'missing_173_summary.json',counts)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('r174',type=Path);main(p.parse_args().r174.resolve())
