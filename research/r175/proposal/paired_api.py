"""SPECTRE R175 conditional, measurement-only, cross-energy translator."""
import argparse
from collections import defaultdict
import gzip,json,sys
from pathlib import Path
import numpy as np
from scipy.stats import wasserstein_distance
from proposals import HERE,H2O,TOL,nom,sha


def check_release():
    receipt=json.loads((HERE/'paired_point_lock.json').read_text())
    for name,d in receipt['sha'].items():
        if sha(HERE/name)!=d:raise ValueError('Changed conditional policy file '+name)
    if receipt['share']!=.75:raise ValueError('Unexpected conditional height share')
    return receipt['share']


def predict(wet_rows,measured_intact_rows,r174,historical_folds=False):
    """Normal form or ordinary spectral JSON records. Only explicit measured intact observations may be donors."""
    share=check_release()
    sys.path.insert(0,str(Path(r174).resolve()))
    from study import components,get_lock,output,parents
    from vertices import targets
    from mechanism import initial_score
    from translate171 import instrument_name,program_name,safe_peaks,consensus,WET
    policy,gaps,heads=get_lock();bs=parents()
    prepared=[];keys=[];cases=[]
    for i,record in enumerate(wet_rows):
        if 'raw_wet' in record:
            r={k:record[k] for k in ('raw_wet','wet_prec','wm','ww','program','instrument')}
            key=record.get('molecule_id',record.get('key'));case=record.get('case',record.get('spectrum_id'))
            if record.get('adduct',WET)!=WET:continue
        else:
            if not bs[-1].supports(record):continue
            m,w=record['ms2_mzs'],record['ms2_normalized_intensities'];prec=float(record['precursor_mz'])
            wm,ww=safe_peaks(m,w,prec);program,instrument=bs[-1].signature(record)
            r=dict(raw_wet=[[m,w]],wm=wm,ww=ww,wet_prec=prec,program=program,instrument=instrument)
            key=record.get('molecule_id');case=record.get('spectrum_id')
        r.update(wm=np.array(r['wm']),ww=np.array(r['ww']),instrument=instrument_name(r['instrument']),program=program_name(r['program']))
        if (r['program'],r['instrument']) not in bs[-1].allowed:continue
        if historical_folds and 'fold' in record:r['fold']=int(record['fold'])
        if isinstance(key,str) and not key.strip():key=None
        if key is not None:r['group']=('measured_identifier',key)
        prepared.append(r);keys.append(key);cases.append(case if case is not None else str(i))
    if not prepared:return []
    # Index only declarations here. Mass arrays for a current-program intact spectrum are never requested for that query.
    index=defaultdict(lambda:defaultdict(list));source_ids={}
    for a in measured_intact_rows:
        if a.get('adduct')!='[M+H]+' or str(a.get('spectrum_origin','')).lower()!='measured':continue
        key=a.get('molecule_id',a.get('key'))
        if key is None or (isinstance(key,str) and not key.strip()):continue
        inst=instrument_name(a.get('instrument_type',a.get('instrument')))
        program=program_name(a.get('collision_energy_ev',a.get('program')))
        if (program,inst) not in bs[-1].allowed:continue
        prec=float(a.get('precursor_mz',a.get('dry_prec',float('nan'))))
        if not np.isfinite(prec) or prec<=11.51:continue
        ids=a.get('source_ids') or ([a['spectrum_id']] if a.get('spectrum_id') is not None else [])
        for sid in ids:
            sid=str(sid)
            signature=(key,inst,program)
            if sid in source_ids and source_ids[sid]!=signature:raise ValueError('An acquisition ID names multiple source conditions')
            source_ids[sid]=signature
        index[key,inst][program].append((prec,tuple(map(str,ids)),a))
    cells=components(prepared,bs,gaps,heads);out=[]
    for q,c,key,case in zip(prepared,cells,keys,cases,strict=True):
        pm,ph=output(c,q['wet_prec']);src=[];used=[]
        for program,group in sorted(index.get((key,q['instrument']),{}).items()):
            if program==q['program']:continue
            measured=[];amplitudes=[];records=[];seen=set()
            for prec,ids,atom in group:
                if abs(prec-q['wet_prec']-H2O)>TOL or (ids and seen.intersection(ids)):continue
                m=atom.get('ms2_mzs',atom.get('dm'));w=atom.get('ms2_normalized_intensities',atom.get('dw'))
                if m is None or w is None:continue
                # The scored experiment uses producer spectra in retained, consensus-normalized form.
                if atom.get('retained_consensus',False):
                    ma=np.asarray(m,float);ha=np.asarray(w,float)
                    valid=(ma.ndim==1 and ma.shape==ha.shape and len(ha)>0 and np.isfinite(ma).all() and
                           np.isfinite(ha).all() and (ha>0).all() and (np.diff(ma)>=0).all() and len(ma)<=40)
                    if not valid:raise ValueError('Malformed retained measured spectrum')
                    ha=ha/ha.max()
                else:
                    ma,ha=safe_peaks(m,w,prec)
                    if len(ma):ma,ha=consensus([ma],[ha])
                if not len(ma):continue
                measured.append(ma);amplitudes.append(ha);seen.update(ids);records.extend(ids)
            if measured:
                ma,ha=(measured[0],amplitudes[0]) if len(measured)==1 else consensus(measured,amplitudes)
                src.append((program,ma,ha));used.append(dict(program=program,source_ids=records))
        cm=c['m'];idx=np.flatnonzero(~c['old_allowed']);rs=initial_score(c,policy)
        extra=cm[idx[np.argsort(-rs[idx],kind='stable')]]
        m,h=pm,ph
        if src:
            v=np.concatenate([ma for _,ma,ha in src]);w=np.concatenate([ha for _,ma,ha in src])
            new,_,_=nom((v,w,np.zeros(len(v),int)),None,cm,q['wet_prec']);take=min(len(extra),len(new),32)
            roster=np.sort(np.r_[c['old'],extra[:len(extra)-take],new[:take]])
            prior=np.zeros(len(roster));ix=np.searchsorted(roster,pm);np.testing.assert_equal(roster[ix],pm);prior[ix]=ph
            cur=list(map(float,q['program'].split('|')))
            weights=[1/(1+wasserstein_distance(cur,list(map(float,prog.split('|'))))/20) for prog,_,_ in src]
            signal=np.average([targets(roster,ma,ha) for _,ma,ha in src],weights=weights,axis=0)
            mixed=(1-share)*prior+share*signal;mixed/=mixed.max();order=np.argsort(-mixed,kind='stable')
            ix=np.sort(order[mixed[order]>0][:40]);m,h=roster[ix],mixed[ix]
        out.append(dict(case=case,molecule_id=key,program=q['program'],observed_intact_companions=used,
            estimator='R175_measured_cross_energy' if src else 'R171',mz=m.tolist(),height=h.tolist(),
            parent_mz=pm.tolist(),parent_height=ph.tolist(),original_allowed=c['old'].tolist()))
    return out


def load(p):
    with (gzip.open(p,'rt') if str(p).endswith('.gz') else p.open()) as f:
        return [json.loads(v) for v in f if v.strip()] if '.jsonl' in p.suffixes else json.load(f)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('r174',type=Path);p.add_argument('wet',type=Path);p.add_argument('intact',type=Path);p.add_argument('output',type=Path)
    args=p.parse_args();data=predict(load(args.wet),load(args.intact),args.r174)
    with (gzip.open(args.output,'wt') if str(args.output).endswith('.gz') else args.output.open('w')) as f:json.dump(data,f,separators=(',',':'),allow_nan=False)
