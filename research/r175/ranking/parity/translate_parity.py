"""Run the R175 consensus-matched research adapter on ordinary spectral rows."""
import argparse,gzip,json,sys
from pathlib import Path
from parity import singleton


def translate_rows(rows,package,name):
    sys.path.insert(0,str(package))
    from study import components,output,get_lock
    from translate171 import Translator,H2O
    model=Translator.load(package/'parent/model.joblib')
    opts=[];src=[];original=[]
    for r in rows:
        if not model.supports(r):continue
        rm,rw=r['ms2_mzs'],r['ms2_normalized_intensities'];p=float(r['precursor_mz'])
        m,w=singleton(rm,rw,p)
        fixed=dict(r,ms2_mzs=m.tolist(),ms2_normalized_intensities=w.tolist())
        if not model.supports(fixed):continue
        opts.append(fixed);original.append(r)
        pr,inst=model.signature(r);gid=r.get('molecule_id')
        if gid is not None and (not isinstance(gid,str) or gid.strip()):group=('explicit',gid)
        else:group=None
        src.append(dict(wm=m,ww=w,wet_prec=p,raw_wet=[[rm,rw]],program=pr,instrument=inst,group=group))
    if name not in ('R171','R174'):raise ValueError('Choose R171 or R174')
    if not opts:return []
    if name=='R171':
        out=model.predict(opts)
    else:
        pol,gaps,heads=get_lock();out=model.predict(opts,'copy')
        for s,c,o in zip(src,components(src,{-1:model},gaps,heads),out,strict=True):
            m,h=output(c,s['wet_prec'],pol);o['ms2_mzs']=m.tolist();o['ms2_normalized_intensities']=h.tolist()
    for o in out:
        o['spectrum_origin']='R175_research_consensus_adapter'
        o['intensity_estimator']=name
        o['input_processing']='Top 40 measured in-range products, same single-acquisition consensus as paired fitting'
    return out


def read(path):
    fp=gzip.open if path.suffix=='.gz' else open
    with fp(path,'rt') as f:
        return [json.loads(s) for s in f if s.strip()] if '.jsonl' in path.suffixes else json.load(f)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('r174_release',type=Path);p.add_argument('input',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--point-model',choices=['R171','R174'],default='R171');a=p.parse_args()
    o=translate_rows(read(a.input),a.r174_release,a.point_model)
    fp=gzip.open if a.output.suffix=='.gz' else open
    with fp(a.output,'wt') as f:
        if '.jsonl' in a.output.suffixes:
            for row in o:f.write(json.dumps(row,allow_nan=False,separators=(',',':'))+'\n')
        else:json.dump(o,f,allow_nan=False,separators=(',',':'))
