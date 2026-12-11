"""Fit product m/z residuals with measured spectral anchors and leave-scaffold-out atlas neighbors."""
from collections import Counter
import gzip,hashlib,json,sys
from pathlib import Path
import joblib
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
HERE=Path(__file__).resolve().parent
H2O=18.010564684


class Atlas:
    def __init__(self,rows):
        source=[]
        multiplicity=Counter(r['key'] for r in rows)
        for r in rows:
            for m,w in zip(r['dm'],r['dw'],strict=True):
                source.append((m,r['dry_prec']-m,w**.5/multiplicity[r['key']],r['scaffold']))
        self.channels=[]
        for col in [0,1]:
            ix=np.argsort([a[col] for a in source])
            self.channels.append(tuple(np.asarray([source[j][k] for j in ix]) for k in (col,2,3)))


def anchor(mass,height,q):
    lo=np.searchsorted(mass,q-.018);hi=np.searchsorted(mass,q+.018,'right')
    if lo==hi:return [0.,0.,0.]
    m=mass[lo:hi];w=height[lo:hi];i=np.argmax(w)
    return [(m[i]-q)*1000,w[i],np.average(m-q,weights=w)*1000]


def density(channel,q,sc):
    m,w,s=channel
    a=np.searchsorted(m,q-.018);b=np.searchsorted(m,q+.018,'right')
    if a==b:return [0.]*5
    keep=s[a:b]!=sc;v=m[a:b][keep];h=w[a:b][keep]
    if not len(h):return [0.]*5
    d=(v-q)*1000
    # Find densest two-millidalton bin; treat skew, local modes and saturation separately.
    bins=np.clip(((d+18)/2).astype(int),0,17)
    counts=np.bincount(bins,weights=h,minlength=18);i=np.argmax(counts);use=bins==i
    med=d[np.searchsorted(np.cumsum(h),.5*h.sum()).clip(0,len(d)-1)]
    return [med,np.average(d[use],weights=h[use]),np.average(d,weights=h),np.log1p(h.sum()),counts[i]/h.sum()]


def featurize(r,pm,ph,own,others,atlas):
    m,w,_=own;out=[]
    for x,height in zip(pm,ph,strict=True):
        channels=[]
        for delta in (0.,H2O,-H2O):
            channels+=anchor(m,w,x-delta)
        for delta in (0.,H2O):
            values=[anchor(t[0],t[1],x-delta) for t in others]
            channels+=max(values,key=lambda a:a[1],default=[0.]*3)
        for chan,query in zip(atlas.channels,(x,r['wet_prec']+H2O-x)):
            channels+=density(chan,query,r.get('scaffold',''))
        out.append([x,r['wet_prec']+H2O-x,height,len(m),len(others),float(r['program'].split('|')[0]),x/r['wet_prec'],*channels])
    return np.array(out,dtype='f4')


def prepare(rows,bases,pol,gaps,heads,atlas,held=None):
    from study import components,output
    from vertices import raw_view,peer_index
    from metrics173 import measured_assignment
    cells=components(rows,bases,gaps,heads) if held is None else None
    views=[raw_view(r) for r in rows];peers=peer_index(rows);records=[]
    for j,r in enumerate(rows):
        if cells is not None:pm,ph=output(cells[j],r['wet_prec'],pol)
        else:
            e=held[r['key'],r['program']];pm=np.asarray(e['mz']);ph=np.asarray(e['height'])
        x=featurize(r,pm,ph,views[j],[views[i] for i in peers[j]],atlas)
        if 'dm' in r:
            ids,_=measured_assignment(pm,ph,r['dm'],r['dw'])
        else:ids=None
        records.append((r,pm,ph,x,ids))
    return records


def predict_rows(records,model):
    allx=np.vstack([rec[3] for rec in records]);cor=np.clip(model.predict(allx)*.001,-.012,.012)
    out=[];n=0
    for r,pm,ph,x,ids in records:
        gap=np.diff(pm);d=cor[n:n+len(pm)];n+=len(pm)
        d=np.clip(d,-.49*np.r_[np.inf,gap],.49*np.r_[gap,np.inf])
        out.append(dict(key=r['key'],program=r['program'],mz=(pm+d).tolist(),height=ph.tolist()))
    return out


def result(records,new):
    from metrics173 import measured_assignment
    donors={};detail=[]
    for (r,pm,h,x,ids),d in zip(records,new,strict=True):
        nm=np.array(d['mz']);use=ids>=0; m=r['dm'][ids[use]];good=r['dw'][ids[use]]
        old=abs(m-pm[use]);n=abs(m-nm[use]);tol=np.maximum(.004,m*16e-6)
        re,_=measured_assignment(nm,h,r['dm'],r['dw'])
        detail.append(dict(key=r['key'],program=r['program'],original_matches=int(use.sum()),new_matches=int(sum(re>=0)),
            absolute_error_before_mDa=float(1000*old.sum()),absolute_error_after_mDa=float(1000*n.sum()),
            inside_original=int(sum(old<=tol)),inside_new=int(sum(n<=tol)),
            strong_matched=int(sum(good>=.5)),strong_inside_original=int(sum((good>=.5)&(old<=tol))),strong_inside_new=int(sum((good>=.5)&(n<=tol)))))
    totals={k:sum(x[k] for x in detail) for k in detail[0] if k not in ('key','program')};N=totals['original_matches']
    numeric=dict(n_molecules=len({v['key'] for v in detail}),cells=len(detail),**totals,
        mean_before_mDa=totals['absolute_error_before_mDa']/N,mean_after_mDa=totals['absolute_error_after_mDa']/N,
        tight_before=totals['inside_original']/N,tight_after=totals['inside_new']/N)
    return numeric,detail


def save_gz(name,data):
    with gzip.GzipFile(str(HERE/name),'wb',mtime=0) as f:f.write(json.dumps(data,separators=(',',':')).encode())


def main(package):
    sys.path.insert(0,str(package))
    from study import get_lock,parents,partition,load_rows
    from translate171 import safe_peaks
    allr=load_rows('train');fit=[r for r in allr if partition(r)];cal=[r for r in allr if not partition(r)]
    pol,gaps,heads=get_lock();bases=parents();atlas=Atlas(fit)
    rec=prepare(fit,bases,pol,gaps,heads,atlas);X=[];y=[];w=[]
    sizes=Counter(r['key'] for r in fit)
    for r,m,h,x,idx in rec:
        keep=idx>=0;X.extend(x[keep]);y.extend((r['dm'][idx[keep]]-m[keep])*1000)
        w.extend(np.sqrt(r['dw'][idx[keep]])/sizes[r['key']])
    model=HistGradientBoostingRegressor(loss='absolute_error',learning_rate=.07,max_iter=120,max_leaf_nodes=15,
        min_samples_leaf=40,l2_regularization=.1,random_state=175,early_stopping=False).fit(X,y,sample_weight=w)
    joblib.dump(model,HERE/'mass_residual.joblib',compress=3)
    lock=dict(model_sha256=hashlib.sha256((HERE/'mass_residual.joblib').read_bytes()).hexdigest(),fit_molecules=len({r['key'] for r in fit}),
              matched_fit_peaks=len(y),protocol=hashlib.sha256((HERE/'protocol.md').read_bytes()).hexdigest())
    (HERE/'fit_lock.json').write_text(json.dumps(lock,indent=2));scores={};cell_details={}
    for name in ['internal','historical','clean_dev']:
        if name=='internal':rows=cal
        elif name=='historical':rows=load_rows(name)
        else:rows=[r for r in load_rows('dev') if r['key']!='HVKAFWVJCVJLRM']
        pred=None
        if name!='internal':
            pp=package/'results'/('historical_spectra.json.gz' if name=='historical' else 'dev_spectra.json.gz')
            pred={(d['key'],d['program']):d for d in json.load(gzip.open(pp)) if d['arm']=='R174'}
        rec=prepare(rows,bases,pol,gaps,heads,atlas,pred);new=predict_rows(rec,model)
        scores[name],cell_details[name]=result(rec,new)
        save_gz(name+'_predictions.json.gz',new);print(name,scores[name],flush=True)
        if name=='internal' and not (scores[name]['tight_after']>scores[name]['tight_before'] and scores[name]['mean_after_mDa']<scores[name]['mean_before_mDa']):break
    (HERE/'result.json').write_text(json.dumps(scores,indent=2));save_gz('cells.json.gz',cell_details)
    if 'historical' in scores:
        rr=[];ids=[]
        for raw in (json.loads(s) for s in gzip.open(package/'inputs/ordinary_wet.jsonl.gz')):
            rm,rw=raw['ms2_mzs'],raw['ms2_normalized_intensities'];p=raw['precursor_mz']
            m,w=safe_peaks(rm,rw,p);pr,ins=bases[-1].signature(raw)
            rr.append(dict(key=raw['molecule_id'],group=raw['molecule_id'],program=pr,instrument=ins,
                wet_prec=p,wm=m,ww=w,raw_wet=[[rm,rw]]));ids.append(raw['spectrum_id'])
        new=predict_rows(prepare(rr,bases,pol,gaps,heads,atlas),model)
        for d,k in zip(new,ids):d['spectrum_id']=k
        save_gz('ordinary_predictions.json.gz',new)


if __name__=='__main__':main(Path(sys.argv[1]))
