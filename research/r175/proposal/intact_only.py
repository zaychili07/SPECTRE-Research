"""Same observed alternate intact scans without using wet fragment information. Grade paired cases separately."""
from collections import defaultdict
import sys
from pathlib import Path
import numpy as np
from scipy.stats import wasserstein_distance


def controls(wet_rows,intact_rows,predictions,r174):
    sys.path.insert(0,str(Path(r174).resolve()))
    from translate171 import safe_peaks,consensus,merge,program_name,instrument_name,H2O,TOL
    from vertices import targets
    by=defaultdict(list)
    for rec in intact_rows:
        key=rec.get('molecule_id',rec.get('key'));pr=program_name(rec.get('collision_energy_ev',rec.get('program')))
        if rec.get('spectrum_origin')=='measured' and rec.get('adduct')=='[M+H]+':
            by[key,pr].append(rec)
    input_row={r.get('case',r.get('spectrum_id',str(i))):r for i,r in enumerate(wet_rows)}
    output={}
    for out in predictions:
        case=out['case'];r=input_row[case];key=out['molecule_id'];pr=out['program']
        expect=r.get('wet_prec',r.get('precursor_mz'))+H2O
        inst=instrument_name(r.get('instrument',r.get('instrument_type')))
        alternatives=[]
        for accepted in out['observed_intact_companions']:
            alt=accepted['program'];ids=set(accepted['source_ids']);group=[];seen=set()
            for s in by[key,alt]:
                own=set(map(str,s.get('source_ids') or [s['spectrum_id']] if s.get('spectrum_id') is not None else s.get('source_ids',[])))
                if ids and not own.intersection(ids):continue
                if own and seen.intersection(own):continue
                if instrument_name(s.get('instrument_type',s.get('instrument')))!=inst:continue
                prec=s.get('precursor_mz',s.get('dry_prec'))
                if abs(prec-expect)>TOL:continue
                m=s.get('ms2_mzs',s.get('dm'));h=s.get('ms2_normalized_intensities',s.get('dw'))
                if s.get('retained_consensus',False):
                    m,h=np.asarray(m,float),np.asarray(h,float);h=h/h.max()
                else:
                    m,h=safe_peaks(m,h,prec)
                    if len(m):m,h=consensus([m],[h])
                if len(m):group.append((m,h));seen.update(own)
            if not group:raise ValueError('An accepted source is absent')
            m,h=group[0] if len(group)==1 else consensus([z[0] for z in group],[z[1] for z in group])
            dist=wasserstein_distance(list(map(float,pr.split('|'))),list(map(float,alt.split('|'))))
            alternatives.append((dist,alt,m,h))
        if not alternatives:
            data=[out['parent_mz'],out['parent_height']]
            output[case]={'weighted_intact_only':data,'closest_intact_only':data,'paired':False}
            continue
        ordered=sorted(alternatives,key=lambda t:(t[0],t[1]));closest=[a.tolist() for a in ordered[0][2:]]
        # A reference spectrum may have products above a slightly different query precursor;
        # use the same physically admitted range as the paired translator.
        weight=np.array([1/(1+d/20) for d,_,_,_ in alternatives]);weight/=weight.sum()
        all_m=np.concatenate([a[2] for a in alternatives]);all_h=np.concatenate([w*a[3] for w,a in zip(weight,alternatives)])
        valid=(all_m>10)&(all_m<expect-1.51)
        centers,_=merge(all_m[valid],all_h[valid])
        if not len(centers):raise ValueError('No source product in range')
        amps=sum(w*targets(centers,z[2],z[3]) for w,z in zip(weight,alternatives))
        ix=np.argsort(-amps,kind='stable');ix=np.sort(ix[amps[ix]>0][:40]);h=amps[ix]/amps[ix].max()
        output[case]=dict(weighted_intact_only=[centers[ix].tolist(),h.tolist()],closest_intact_only=closest,paired=True)
    return output
