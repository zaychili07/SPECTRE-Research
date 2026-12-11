"""Serve frozen R174 heights with R175 product mass correction on measured wet inputs."""
import argparse,gzip,hashlib,json,sys
from pathlib import Path
import joblib
from centers import Atlas,prepare,predict_rows


def predict(rows,package):
    sys.path.insert(0,str(package))
    from study import parents,load_rows,partition,get_lock
    from translate171 import safe_peaks,H2O
    here=Path(__file__).resolve().parent;lock=json.loads((here/'fit_lock.json').read_text())
    model_file=here/'mass_residual.joblib'
    if hashlib.sha256(model_file.read_bytes()).hexdigest()!=lock['model_sha256']:raise ValueError('Product-mass calibration model changed')
    base=parents();point=base[-1];prep=[];sources=[]
    for i,r in enumerate(rows):
        if not point.supports(r):continue
        rm,rh=r['ms2_mzs'],r['ms2_normalized_intensities'];pr=float(r['precursor_mz'])
        m,w=safe_peaks(rm,rh,pr);prog,inst=point.signature(r);ident=r.get('molecule_id')
        group=('id',ident) if ident is not None and (not isinstance(ident,str) or ident.strip()) else None
        prep.append(dict(key=i,group=group,wm=m,ww=w,raw_wet=[[rm,rh]],wet_prec=pr,program=prog,instrument=inst))
        sources.append(r)
    if not prep:return []
    atlas=Atlas([r for r in load_rows('train') if partition(r)])
    pol,gaps,h=get_lock();records=prepare(prep,base,pol,gaps,h,atlas)
    mass=predict_rows(records,joblib.load(model_file))
    out=[]
    for r,p in zip(sources,mass,strict=True):
        out.append(dict(r,adduct='[M+H]+',precursor_mz=float(r['precursor_mz'])+H2O,ms2_mzs=p['mz'],
            ms2_normalized_intensities=p['height'],spectrum_origin='R175_research_product_center',
            intensity_estimator='R174_research',measured_precursor_adduct=r['adduct']))
    return out


if __name__=='__main__':
    pa=argparse.ArgumentParser();pa.add_argument('r174_release',type=Path);pa.add_argument('input',type=Path);pa.add_argument('output',type=Path)
    a=pa.parse_args();op=lambda path:gzip.open if path.suffix=='.gz' else open
    with op(a.input)(a.input,'rt') as f:rows=[json.loads(s) for s in f if s.strip()] if '.jsonl' in a.input.suffixes else json.load(f)
    out=predict(rows,a.r174_release)
    with op(a.output)(a.output,'wt') as f:
        if '.jsonl' in a.output.suffixes:
            for r in out:f.write(json.dumps(r,allow_nan=False,separators=(',',':'))+'\n')
        else:json.dump(out,f,allow_nan=False,separators=(',',':'))
