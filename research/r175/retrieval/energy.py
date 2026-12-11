"""Evaluate energy interpolation on already-public paired NP examples without changing the recorded acquisition."""
import argparse,gzip,hashlib,json,sys
from collections import Counter
from pathlib import Path
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

HERE=Path(__file__).resolve().parent
H2O=18.010564684
TOL=.018
NATIVE=(20.,40.,60.)
COLS=['inchikey','inchikey14','adduct','instrument_type','ionization_mode','collision_energy_ev','precursor_mz',
      'ms2_mzs','ms2_normalized_intensities','base_peak_intensity']

def write(name,obj):
    (HERE/name).write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')

def vector(r):
    return tuple(float(x) for x in r['collision_energy_ev'])

def obs(r):
    return {k:r[k] for k in ('instrument_type','ionization_mode','adduct','precursor_mz','ms2_mzs',
                              'ms2_normalized_intensities','collision_energy_ev','base_peak_intensity')}

def extract(source,r174):
    import pyarrow.parquet as pq
    t=pq.read_table(source,columns=COLS,filters=[('ingest_lib','=','enveda-np-examples')]).to_pylist()
    raw_ids={r['inchikey14'] for r in t}
    included=[r for r in t if r['adduct']=='[M-H2O+H]+' and r['ionization_mode'].lower()=='positive']
    names={k:'NP%03d'%(i+1) for i,k in enumerate(sorted(set(r['inchikey'] for r in included)))}
    from study import load_rows
    train_keys={r['source_key'].split('-')[0] for split in ('train','historical','dev') for r in load_rows(split)}
    records=[]
    for i,w in enumerate(included):
        support=[r for r in t if r['adduct']=='[M+H]+' and r['ionization_mode'].lower()=='positive'
              and r['inchikey']==w['inchikey'] and r['instrument_type']==w['instrument_type'] and vector(r)==vector(w)]
        good=[r for r in support if abs(r['precursor_mz']-w['precursor_mz']-H2O)<=TOL]
        dry=min(good,key=lambda r:abs(r['precursor_mz']-w['precursor_mz']-H2O)) if good else None
        records.append(dict(key=names[w['inchikey']],scan=i,wet=obs(w),dry=obs(dry) if dry else None,
          potential_same_acquisition_setting=len(support),precursor_compatible_pairs=len(good),
          historical_connectivity_overlap=w['inchikey14'] in train_keys))
    with gzip.GzipFile(str(HERE/'public_np_pairs.json.gz'),'wb',mtime=0) as z:z.write(json.dumps(records,separators=(',',':')).encode())
    write('public_np_source.json',dict(public_training_total_rows=pq.ParquetFile(source).metadata.num_rows,
          public_np_spectra=len(t),public_np_connectivities=len(raw_ids),wet_spectra=len(records),wet_identities=len(names),
          official_train_columns=pq.ParquetFile(source).schema_arrow.names,wet_programs=dict(Counter('/'.join(map(str,vector(r))) for r in included)),
          R174_historical_train_dev_connectivity_overlap=len({r['inchikey14'] for r in included}&train_keys)))

def weights(ev):
    if not ev or any(x<20 or x>60 for x in ev):return None
    if tuple(ev)==NATIVE:return {'20|40|60':1.}
    result=Counter()
    for val in ev:
        if val in NATIVE:result[str(int(val))]+=1/len(ev);continue
        l,r=(20.,40.) if val<40 else (40.,60.)
        result[str(int(l))]+=(r-val)/((r-l)*len(ev));result[str(int(r))]+=(val-l)/((r-l)*len(ev))
    return dict(sorted(result.items()))

def point(base,raw,safe_peaks):
    ev=vector(raw);ww=weights(ev)
    if ww is None:return None
    prec=raw['precursor_mz'];m,h=safe_peaks(raw['ms2_mzs'],raw['ms2_normalized_intensities'],prec)
    total=None;roster=None
    for name,w in ww.items():
        a,x=base.design(m,h,prec,name);rawh=np.maximum(base.regressor.predict(x),0).clip(0,1)**2
        if roster is None:roster=a;total=np.zeros(len(a))
        else:np.testing.assert_array_equal(a,roster)
        total+=w*rawh
    return safe_peaks(roster,total,prec+H2O),roster

def score(records,r174):
    from translate171 import Translator,safe_peaks,physical_peaks
    from metrics173 import cell_metrics,measured_assignment
    base=Translator.load(r174/'parent/model.joblib')
    counts=Counter();results=[];traces=[];sources=Counter();eligible=[]
    for row in records:
        counts['wet_scans']+=1
        w,d=row['wet'],row['dry']
        if row['potential_same_acquisition_setting']:counts['same_program_full_key']+=1
        if not d:continue
        counts['with_compatible_intact']+=1
        s=weights(vector(w))
        if s is None:counts['outside_energy_range']+=1;continue
        prec=w['precursor_mz'];m,h=safe_peaks(w['ms2_mzs'],w['ms2_normalized_intensities'],prec)
        dm,dh=safe_peaks(d['ms2_mzs'],d['ms2_normalized_intensities'],d['precursor_mz'])
        if min(len(m),len(dm))<2:counts['too_few_products']+=1;continue
        counts['graded_scans']+=1;eligible.append(row['key'])
        (pm,ph),roster=point(base,w,safe_peaks)
        models={'bridge':(pm,ph),'fixed40':base.translation(m,h,prec,'40','learned'),
                'copy':physical_peaks(m,h,prec,'copy'),'shift':physical_peaks(m,h,prec,'shift'),
                'physical':physical_peaks(m,h,prec,'physical')}
        t=dict(key=row['key'],public_training_row=row['scan'],reported_instrument=w['instrument_type'],
               actual_energy_ev=list(vector(w)),weights=s,precursor_error_da=d['precursor_mz']-w['precursor_mz']-H2O,
               wet_apex=w['base_peak_intensity'],dry_apex=d['base_peak_intensity'],predicted_products=[])
        for arm,(a,b) in models.items():
            v=cell_metrics(a,b,dm,dh,roster)
            results.append(dict(key=row['key'],scan=row['scan'],program=str(vector(w)),arm=arm,**v))
        for j in np.flatnonzero(dh>=.5):
            direct=bool(np.any(np.abs(m-dm[j])<=TOL));shift=bool(np.any(np.abs(m+H2O-dm[j])<=TOL))
            reachable=bool(np.any(abs(roster-dm[j])<=TOL))
            category=('direct_and_shift' if direct and shift else 'direct_only' if direct else 'shift_only' if shift else 'neither')
            sources[category]+=1;sources['strong_total']+=1;sources['strong_reachable']+=int(reachable)
            t['predicted_products'].append(dict(measured_mz=float(dm[j]),height=float(dh[j]),wet_support=category,mass_reachable=reachable))
        traces.append(t)
    write('np_energy_evidence.json',traces)
    frame=pd.DataFrame(results);frame.to_csv(HERE/'np_energy_cells.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    cols=['strong_shortfall','all_strong_shortfall','nsse','false_intensity','cosine']
    g=frame.groupby(['key','arm'])[cols].mean()
    means=g.groupby('arm').mean().T.to_dict()
    by={}
    for p,f in frame.groupby('program'):
        by[p]=dict(scans=int(f.scan.nunique()),molecules=int(f.key.nunique()),averages=f.groupby(['key','arm'])[cols].mean().groupby('arm').mean().T.to_dict())
    delta={}
    for control in ('fixed40','copy','shift','physical'):
        diff=g.xs('bridge',level=1)-g.xs(control,level=1);delta[control]={}
        for col in cols:
            v=diff[col].dropna().to_numpy();ix=np.random.default_rng(175).integers(len(v),size=(6000,len(v)))
            delta[control][col]=dict(n=len(v),delta=float(v.mean()),ci95=np.quantile(v[ix].mean(1),[.025,.975]).tolist())
    return dict(coverage={**counts,'graded_molecules':len(set(eligible))},source_evidence=dict(sources),
                means=means,bridge_minus_control=delta,by_program=by)

def main():
    p=argparse.ArgumentParser();p.add_argument('r174',type=Path);p.add_argument('--official-train',type=Path)
    a=p.parse_args();sys.path[:0]=[str(a.r174.resolve()),str(a.r174.resolve()/'parent')]
    if a.official_train is not None:extract(a.official_train,a.r174)
    rec=json.load(gzip.open(HERE/'public_np_pairs.json.gz'))
    outcome=score(rec,a.r174);outcome['protocol_sha256']=hashlib.sha256((HERE/'energy_protocol.md').read_bytes()).hexdigest()
    write('np_energy_results.json',outcome)
    print(outcome['coverage'],outcome['means'],flush=True)

if __name__=='__main__':
    with threadpool_limits(1):main()
