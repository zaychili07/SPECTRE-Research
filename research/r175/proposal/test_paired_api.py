import argparse,gzip,json
from pathlib import Path
import sys
import numpy as np
from paired_api import predict
from intact_only import controls
from public_confirmation import scores
from proposals import HERE,save


def normalized(rows):
    wet=[];obs=[]
    for r in rows:
        case=r['key']+'@'+r['program']
        wet.append(dict(case=case,key=r['key'],instrument=r['instrument'],program=r['program'],wm=r['wm'].tolist(),
            ww=r['ww'].tolist(),raw_wet=r['raw_wet'],wet_prec=r['wet_prec'],**({'fold':r['fold']} if 'fold' in r else {})))
        obs.append(dict(case=case,molecule_id=r['key'],spectrum_origin='measured',adduct='[M+H]+',program=r['program'],
            instrument=r['instrument'],precursor_mz=r['dry_prec'],retained_consensus=True,source_ids=r.get('intact_source_titles',r.get('dry_scans',[])),
            ms2_mzs=r['dm'].tolist(),ms2_normalized_intensities=r['dw'].tolist()))
    return wet,obs


def compare(a,b):
    np.testing.assert_allclose(a,b,atol=1.e-8,rtol=1.e-8)


def main(base):
    sys.path.insert(0,str(base))
    from study import load_rows,partition
    results={};audit={}
    for name in ('calibration','historical','clean_dev'):
        rows=[r for r in load_rows('train') if not partition(r)] if name=='calibration' else load_rows('historical') if name=='historical' else [r for r in load_rows('dev') if r['key']!='HVKAFWVJCVJLRM']
        x,obs=normalized(rows)
        pr=predict(x,obs,base,historical_folds=name=='historical');cc=controls(x,obs,pr,base)
        original={r['key']+'@'+r['program']:r for r in json.load(gzip.open(HERE/(name+'_paired_point_forecasts.json.gz')))}
        mismatch=0
        for r in pr:
            known=original[r['case']]['arms'];compare(r['parent_mz'],known['parent'][0]);compare(r['parent_height'],known['parent'][1])
            try:compare(r['mz'],known['authentic'][0]);compare(r['height'],known['authentic'][1])
            except AssertionError:mismatch+=1
        res,frame=scores(base,x,obs,pr,cc,[])
        results[name]={k:v for k,v in res.items() if k!='full'};audit[name]=dict(scans=len(pr),parent_points_reproduced=len(pr),conditional_forecasts_differing_beyond_tolerance=mismatch)
        print(name,'mismatch',mismatch,'means',results[name]['clean']['means'],flush=True)
    with gzip.open(base/'inputs/ordinary_wet.jsonl.gz','rt') as fp:o=[json.loads(l) for l in fp]
    basepred=predict(o,[],base)
    assert all(r['mz']==r['parent_mz'] and r['height']==r['parent_height'] and not r['observed_intact_companions'] for r in basepred)
    audit['ordinary']=dict(scans=len(basepred),points=sum(len(r['mz']) for r in basepred),all_fallback=True)
    # Inject forbidden comparators intentionally. None may alter the wet-only predictions.
    q=o[0];key=q['molecule_id'];test=dict(q,spectrum_origin='measured',adduct='[M+H]+',precursor_mz=q['precursor_mz']+18.010564684)
    invalid=[test,dict(test,collision_energy_ev=[60],molecule_id='different-molecule'),
        dict(test,collision_energy_ev=[60],spectrum_origin='R171_predicted_intact'),dict(test,collision_energy_ev=[60],precursor_mz=q['precursor_mz']+19),
        dict(test,collision_energy_ev=[60],instrument_type='different-instrument')]
    invalid=[dict(v,spectrum_id='negative-control-'+str(i)) for i,v in enumerate(invalid)]
    got=predict([q],invalid,base)[0];assert got['estimator']=='R171' and not got['observed_intact_companions']
    audit['same_program_wrong_identity_predicted_wrong_mass_wrong_instrument_rejected']=True
    try:predict([q],[test,dict(test,collision_energy_ev=[60],molecule_id='different-molecule')],base)
    except ValueError:audit['duplicate_source_id_conflict_rejected']=True
    else:raise ValueError('Conflicting source ID accepted')
    save(HERE/'development_intact_only_results.json',results);save(HERE/'api_verification.json',audit)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('r174',type=Path);main(p.parse_args().r174.resolve())
