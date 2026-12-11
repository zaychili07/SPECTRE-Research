"""Portable replay of frozen public forecasts, controls, gain/displacement counts and original R171 outputs."""
import argparse,gzip,json,sys,zipfile
from pathlib import Path
import numpy as np
from proposals import HERE,sha,near
from paired_api import predict
from public_confirmation import scores
from intact_only import controls


def load_gz(name):
    return json.load(gzip.open(HERE/name))


def close(a,b,atol=1e-10):
    np.testing.assert_allclose(a,b,atol=atol,rtol=0)


def compare(x,y):
    if isinstance(y,dict):
        assert set(x)==set(y)
        for k,v in y.items():compare(x[k],v)
    elif isinstance(y,list):
        for a,b in zip(x,y,strict=True):compare(a,b)
    elif isinstance(y,(float,int)):close(x,y)
    else:assert x==y


def main(base,full):
    sys.path.insert(0,str(base))
    from study import load_rows,partition
    for name in ('public_evaluation_lock.json','conditional_release_lock.json'):
        lock=json.loads((HERE/name).read_text());assert all(sha(HERE/k)==v for k,v in lock.items())
    source=json.loads((HERE/'released_confirmation_bind.json').read_text())
    assert all(sha(HERE/k)==v for k,v in source['hashed_public_inputs'].items())
    x=load_gz('released_confirmation_wet.json.gz');obs=load_gz('released_confirmation_intact.json.gz')
    actual=load_gz('public_paired_predictions.json.gz');ref_ctrl=load_gz('public_intact_only_predictions.json.gz')
    if full:
        calc=predict(x,obs,base);cc=controls(x,obs,calc,base)
        for a,r in zip(calc,actual,strict=True):
            assert a['case']==r['case'] and a['observed_intact_companions']==r['observed_intact_companions']
            for k in ('parent_mz','parent_height','original_allowed','mz','height'):close(a[k],r[k])
        for q,v in cc.items():
            for k in ('weighted_intact_only','closest_intact_only'):
                close(v[k][0],ref_ctrl[q][k][0]);close(v[k][1],ref_ctrl[q][k][1])
    with zipfile.ZipFile(base/'parent/SPECTRE_R173_intensity_repair.zip') as z:
        saved=json.loads(gzip.decompress(z.read('spectre173/evaluation/confirmation_inputs/parent.json.gz')))
    by={r['case']:r for r in saved}
    for r in actual:
        close(r['parent_mz'],by[r['case']]['ms2_mzs'],2e-5);close(r['parent_height'],by[r['case']]['ms2_normalized_intensities'],2e-6)
    s,_=scores(base,x,obs,actual,ref_ctrl,json.loads((HERE/'released_confirmation_exclusions.json').read_text()))
    compare(s,json.loads((HERE/'public_conditional_results.json').read_text()))
    results=json.loads((HERE/'results.json').read_text());adapt=json.loads((HERE/'adaptive_results.json').read_text())
    checks=0
    for name in ('calibration','historical','clean_dev'):
        rows=([r for r in load_rows('train') if not partition(r)] if name=='calibration' else load_rows('historical') if name=='historical' else [r for r in load_rows('dev') if r['key']!='HVKAFWVJCVJLRM'])
        for mode in ('true','mass','shuffled','adaptive'):
            pr=load_gz(name+'_'+mode+'_predictions.json.gz')
            c=(adapt[name] if mode=='adaptive' else results[name][mode])['counts'];g,l=0,0
            for r,p in zip(rows,pr,strict=True):
                assert r['key']==p['key'] and r['program']==p['program'] and len(p['r174'])==len(p['roster'])
                ok=r['dw']>=.5;m=r['dm'][ok];a=near(np.asarray(p['r174']),m);b=near(np.asarray(p['roster']),m)
                g+=sum(b&~a);l+=sum(a&~b);checks+=1
            assert (g,l)==(c['gained_strong'],c['lost_strong'])
    print(json.dumps(dict(verified_mass_policy_scan_arms=checks,public_baseline_predictions=len(by),frozen_public_scans=len(actual),
        supervised_public_clean_molecules=s['clean']['molecules'],qualifying_companion_scans=s['clean']['paired_scans'],all_spectral_arms_and_controls_recomputed=full),indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('r174',type=Path);p.add_argument('--full',action='store_true')
    a=p.parse_args();main(a.r174.resolve(),a.full)
