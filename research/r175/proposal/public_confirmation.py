import argparse,base64,gzip,hashlib,json,re,sys
from pathlib import Path
import pandas as pd
import numpy as np
from proposals import HERE,sha,save,zipped
from paired_api import predict
from intact_only import controls


def prep(base,project,archive):
    c=project/'spectre173/confirmation';part=c/'custody/confirmation'
    meta=json.loads((c/'selection.json').read_text());assert sha(archive)==meta['july_source_sha256']
    for name,h in meta['partitions']['confirmation']['files'].items():assert sha(part/(name+'.json'))==h
    src={name:json.loads((part/(name+'.json')).read_text()) for name in ('wet','intact','provenance','acquisition_exclusions')}
    fields={r['case']:r for r in src['provenance']}
    assert len(src['wet'])==len(fields)==520
    wet={r['case']:r for r in src['wet']};targets={r['case']:r for r in src['intact']}
    names={title:k for k,r in fields.items() for title in r['wet_titles']}
    assert len(names)==520
    full={};pattern=re.compile(rb'"title":"([^"]+)"')
    for line in gzip.open(archive,'rb'):
        if b'"adduct":"[M-H2O+H]+"' not in line:continue
        s=pattern.search(line);title=s.group(1).decode() if s else ''
        if title not in names:continue
        k=names[title];r=json.loads(line)
        assert k not in full and r['inchikey']==fields[k]['full_key'] and abs(float(r['pepmass'])-wet[k]['precursor_mz'])<.018
        full[k]=[r['mzs'],r['intensities']]
    assert len(full)==520
    x=[];obs=[]
    for k,row in wet.items():
        sid=row['molecule'];prog=row['program'];y=targets[k]
        x.append(dict(case=k,key=sid,instrument=row['instrument_type'],wet_prec=row['precursor_mz'],program=prog,
                      wm=row['ms2_mzs'],ww=row['ms2_normalized_intensities'],raw_wet=[full[k]]))
        obs.append(dict(case=k,molecule_id=sid,program=prog,instrument=row['instrument_type'],spectrum_origin='measured',
                        adduct=y['adduct'],precursor_mz=y['precursor_mz'],retained_consensus=True,
                        source_ids=fields[k]['intact_titles'],ms2_mzs=y['ms2_mzs'],ms2_normalized_intensities=y['ms2_normalized_intensities']))
    zipped(HERE/'released_confirmation_wet.json.gz',x);zipped(HERE/'released_confirmation_intact.json.gz',obs)
    save(HERE/'released_confirmation_exclusions.json',src['acquisition_exclusions'])
    save(HERE/'released_confirmation_bind.json',dict(source_hash=meta['july_source_sha256'],stored_files=meta['partitions']['confirmation']['files'],
        hashed_public_inputs={f:sha(HERE/f) for f in ('released_confirmation_intact.json.gz','released_confirmation_wet.json.gz','released_confirmation_exclusions.json')},
        named_wet_acquisitions=len(full),scaffolds={r['case'].split('@')[0]:r['scaffold'] for r in fields.values()}))


def scores(base,x,observed,forecast,ctrl,excluded,scaffold=None):
    sys.path.insert(0,str(base))
    from metrics173 import cell_metrics
    from study import paired,summarize,changes
    obs={r['case']:r for r in observed};rows=[];paired_n=0
    for pred in forecast:
        case=pred['case'];r=obs[case];sid=r['molecule_id'];y=np.array(r['ms2_normalized_intensities']);m=np.array(r['ms2_mzs'])
        y=y/y.max();valid=bool(pred['observed_intact_companions'])
        for arm,sp in [('parent',(pred['parent_mz'],pred['parent_height'])),('conditional',(pred['mz'],pred['height'])),
                       ('weighted_intact_only',ctrl[case]['weighted_intact_only']),('closest_intact_only',ctrl[case]['closest_intact_only'])]:
            grade=cell_metrics(np.array(sp[0]),np.array(sp[1]),m,y,np.array(pred['original_allowed']))
            rows.append(dict(key=sid,case=case,program=pred['program'],arm=arm,paired=valid,**grade))
    df=pd.DataFrame(rows);out={}
    for name,f in [('full',df),('clean',df[~df.key.isin(excluded)]),('clean_paired_only',df[(~df.key.isin(excluded))&df.paired])]:
        vals={k:summarize(g) for k,g in f.groupby('arm')}
        out[name]=dict(molecules=f.key.nunique(),scans=f.case.nunique(),paired_scans=f[f.paired].case.nunique(),
            means=vals,conditional_vs_parent=changes(vals['parent'],vals['conditional']),
            conditional_vs_intact_only=changes(vals['weighted_intact_only'],vals['conditional']),
            paired_vs_parent=paired(f,'parent','conditional'),paired_vs_intact_only=paired(f,'weighted_intact_only','conditional'))
    return out,df


def main(base,proj,archive,existing):
    if not existing:prep(base,proj,archive)
    files=json.loads((HERE/'public_evaluation_lock.json').read_text())
    assert all(sha(HERE/p)==h for p,h in files.items()),'Modified locked evaluation'
    x=json.load(gzip.open(HERE/'released_confirmation_wet.json.gz'));a=json.load(gzip.open(HERE/'released_confirmation_intact.json.gz'))
    out=predict(x,a,base);ctrl=controls(x,a,out,base)
    # An unchanged baseline must independently equal the released parent *before* outcomes are graded.
    original={r['case']:r for r in json.load(gzip.open(proj/'spectre173/evaluation/confirmation_inputs/parent.json.gz'))}
    assert len(original)==len(out)
    for r in out:
        native=original[r['case']]
        np.testing.assert_allclose(r['parent_mz'],native['ms2_mzs'],atol=2e-5,rtol=0)
        np.testing.assert_allclose(r['parent_height'],native['ms2_normalized_intensities'],atol=2e-6,rtol=0)
    zipped(HERE/'public_paired_predictions.json.gz',out);zipped(HERE/'public_intact_only_predictions.json.gz',ctrl)
    ph=sha(HERE/'public_paired_predictions.json.gz');ch=sha(HERE/'public_intact_only_predictions.json.gz')
    save(HERE/'public_forecast_lock.json',dict(conditional_sha256=ph,intact_only_sha256=ch,molecules=len(set(r['key'] for r in x)),cases=len(x)))
    res,frame=scores(base,x,a,out,ctrl,json.loads((HERE/'released_confirmation_exclusions.json').read_text()))
    frame.to_csv(HERE/'public_condition_cells.csv.gz',index=False,compression={'method':'gzip','mtime':0})
    save(HERE/'public_conditional_results.json',res);print('clean',res['clean']['means'],flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('r174',type=Path);p.add_argument('project',type=Path);p.add_argument('archive',type=Path)
    p.add_argument('--existing',action='store_true');a=p.parse_args();main(a.r174,a.project,a.archive,a.existing)
