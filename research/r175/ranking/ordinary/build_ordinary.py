"""Compute answer-free native R171/R174 spectral contrasts, then judge committed orders."""
import argparse, csv, gzip, hashlib, json, sys
from pathlib import Path
import numpy as np
from scipy.stats import rankdata
from scipy.special import ndtri
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'oracle'))
from build_oracle import clean40
ARMS=['parent','R171','R174','R174_read40']


def norm(x):
    return ndtri((rankdata(x,method='average')-.5)/len(x))


def calculate(project,package):
    from rdkit import RDLogger
    from common162 import cases,write_orders
    from rank import arrays,WATER
    from score171 import slate
    from evidence171 import centered_percentile
    from apply169 import score as reference
    from features import score_slate
    import features
    from contrast168 import Scan
    from translate171 import Translator
    RDLogger.DisableLog('rdApp.*')
    co=json.loads((project/'spectre169/slates/verified.json').read_text())['opposite_panel_coef']
    real={r['spectrum_id']:r for r in json.load(gzip.open(package/'results/ordinary_evidence.json.gz'))}
    model=Translator.load(package/'parent/model.joblib'); masks={'AP':'spectre166/panel','AQ':'spectre166/external/full_panel'}
    out={a:{} for a in ARMS};meta={};saved={}
    (HERE/'data').mkdir(exist_ok=True)
    def cmp(ref,graph):return ((centered_percentile(ref)+centered_percentile(graph))/2).astype('f4')
    for tag,mask in masks.items():
        for q,rows in sorted(cases(project/mask/'masked.parquet').items()):
            with np.load(project/'spectre168/pools/broad'/tag/(q+'.npz')) as z:
                sm=z['sm'];prior,x=arrays(z,any(r['adduct'] in WATER for r in rows))
                parent=np.argsort(-(prior+x@np.array(co[tag])),kind='stable')
            old=np.load(project/'spectre171/scoring'/tag/(q+'.npz'))
            idx=[i for i,r in enumerate(rows) if r['spectrum_id'] in real]
            delta={a:np.zeros(len(sm)) for a in ARMS}
            if idx:
                wet=[rows[i] for i in idx];copy=model.predict(wet,'copy')
                preds=[]
                for r,t in zip(wet,copy,strict=True):
                    d=real[r['spectrum_id']]
                    preds.append(dict(t,ms2_mzs=d['research_mz'],ms2_normalized_intensities=d['research_height']))
                _,fp,_=slate(tag,q);rref=reference(preds,fp)[:,3];rgraph=score_slate(preds,sm)[:,1]
                r174=cmp(rref,rgraph)
                delta['R171']=norm(old['translated'][parent])-norm(old['copy'][parent])
                delta['R174']=norm(r174[parent])-norm(old['copy'][parent])
                oldobs=features.observations
                def all40(rs):
                    scans=[s for r in rs for s in clean40(r,Scan)]
                    if len({(s.adduct,s.energy) for s in scans})!=len(scans):raise ValueError('Unexpected repeat acquisition')
                    return sorted(scans,key=lambda s:(s.adduct,s.energy))
                try:
                    features.observations=all40
                    c40=cmp(old['copy_expert'][:,0],score_slate(copy,sm)[:,1])
                    r40=cmp(rref,score_slate(preds,sm)[:,1])
                finally:features.observations=oldobs
                delta['R174_read40']=norm(r40[parent])-norm(c40[parent])
            for a in ARMS:
                order=np.argsort(-(delta[a]-np.log(np.arange(1,len(sm)+1))),kind='stable')
                out[a][q]=sm[parent[order[:25]]].tolist()
            np.savez_compressed(HERE/'data'/(q+'.npz'),deltas=np.stack([delta[a] for a in ARMS]))
            meta[q]=dict(n=len(sm),eligible=len(idx),panel=tag);saved[q]=out['parent'][q]
    for a in ARMS:write_orders(HERE/(a+'.csv'),out[a])
    (HERE/'lock.json').write_text(json.dumps({a:hashlib.sha256((HERE/(a+'.csv')).read_bytes()).hexdigest() for a in ARMS},indent=2))
    from grade162 import official
    grade={}
    for tag,mask in masks.items():
        gold=json.loads((project/mask/'answers.json').read_text())
        qids=sorted(gold)
        grade[tag]={a:official(qids,gold,out[a]) for a in ARMS}
        for q in qids:
            with np.load(project/'spectre171/results/evidence'/tag/(q+'.npz')) as z:
                meta[q]['true_positions']=np.flatnonzero(z['target']).tolist()
    (HERE/'inputs.json').write_text(json.dumps(dict(meta=meta,organizer=grade),indent=2))
    print('graded',grade,flush=True)


if __name__=='__main__':
    pa=argparse.ArgumentParser();pa.add_argument('project',type=Path);pa.add_argument('package',type=Path)
    a=pa.parse_args();calculate(a.project,a.package)
