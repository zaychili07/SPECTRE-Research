"""Peak-reduction parity on the original masked AP/AQ route, with native official verification."""
import argparse,csv,gzip,hashlib,json,sys
from pathlib import Path
import numpy as np
from scipy.stats import rankdata
from scipy.special import ndtri
from parity import singleton
HERE=Path(__file__).resolve().parent
ARMS=['parent','R171_consensus','R174_consensus','R171_both','R174_both']


def z(a):return ndtri((rankdata(a,method='average')-.5)/len(a))


def main(project,package):
    sys.path.insert(0,str(package))
    from study import components,output,get_lock
    from translate171 import Translator
    from common162 import cases,write_orders
    from rank import arrays,WATER
    from evidence171 import structure_evidence
    from score171 import slate
    from rdkit import RDLogger
    RDLogger.DisableLog('rdApp.*')
    model=Translator.load(package/'parent/model.joblib');pol,g,h=get_lock()
    masks={'AP':'spectre166/panel','AQ':'spectre166/external/full_panel'}
    coef=json.loads((project/'spectre169/slates/verified.json').read_text())['opposite_panel_coef']
    outs={a:{} for a in ARMS};meta={}
    (HERE/'ordinary_data').mkdir(exist_ok=True)
    for tag,mask in masks.items():
        for q,rs in sorted(cases(project/mask/'masked.parquet').items()):
            with np.load(project/'spectre168/pools/broad'/tag/(q+'.npz')) as f:
                sm=f['sm'];pr,x=arrays(f,any(r['adduct'] in WATER for r in rs))
                ix=np.argsort(-(pr+x@np.array(coef[tag])),kind='stable')
            raw=[r for r in rs if model.supports(r)]
            ds={a:np.zeros(len(sm)) for a in ARMS};meta[q]=dict(panel=tag,active=len(raw))
            if raw:
                old=np.load(project/'spectre171/scoring'/tag/(q+'.npz'))['copy']
                _,fp,_=slate(tag,q)
                prep=[];src=[]
                for r in raw:
                    rm,rw=r['ms2_mzs'],r['ms2_normalized_intensities'];p=r['precursor_mz']
                    m,w=singleton(rm,rw,p)
                    prep.append(dict(r,ms2_mzs=m.tolist(),ms2_normalized_intensities=w.tolist()))
                    prog,inst=model.signature(r)
                    src.append(dict(wm=m,ww=w,raw_wet=[[rm,rw]],wet_prec=p,group=q,program=prog,instrument=inst))
                copied=model.predict(prep,'copy');parent=model.predict(prep)
                repaired=[]
                for template,c,r in zip(copied,components(src,{-1:model},g,h),raw,strict=True):
                    m,w=output(c,r['precursor_mz'],pol);repaired.append(dict(template,ms2_mzs=m.tolist(),ms2_normalized_intensities=w.tolist()))
                copy=structure_evidence(copied,sm,fp)[0];aa=structure_evidence(parent,sm,fp)[0];bb=structure_evidence(repaired,sm,fp)[0]
                ds.update(R171_consensus=z(aa[ix])-z(old[ix]),R174_consensus=z(bb[ix])-z(old[ix]),
                          R171_both=z(aa[ix])-z(copy[ix]),R174_both=z(bb[ix])-z(copy[ix]))
            rr=np.arange(1,len(sm)+1)
            for a in ARMS:
                order=np.argsort(-(ds[a]-np.log(rr)),kind='stable')
                outs[a][q]=sm[ix[order[:25]]].tolist()
            np.savez_compressed(HERE/'ordinary_data'/(q+'.npz'),deltas=np.stack([ds[a] for a in ARMS]))
    for a in ARMS:write_orders(HERE/(a+'.csv'),outs[a])
    (HERE/'orders_lock.json').write_text(json.dumps({a:hashlib.sha256((HERE/(a+'.csv')).read_bytes()).hexdigest() for a in ARMS},indent=2))
    from grade162 import official
    grade={}
    for tag,path in masks.items():
        gold=json.loads((project/path/'answers.json').read_text())
        grade[tag]={a:official(sorted(gold),gold,outs[a]) for a in ARMS}
        for q in sorted(gold):
            with np.load(project/'spectre171/results/evidence'/tag/(q+'.npz')) as f:meta[q]['true_positions']=np.flatnonzero(f['target']).tolist()
    (HERE/'ordinary_inputs.json').write_text(json.dumps(dict(meta=meta,organizer=grade),indent=2))
    print('organizer',grade)


if __name__=='__main__':
    pa=argparse.ArgumentParser();pa.add_argument('project',type=Path);pa.add_argument('package',type=Path);a=pa.parse_args();main(a.project,a.package)
