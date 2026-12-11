"""Run four prospectively defined arms without loading the held intact target measurements."""
from prepare_test import HERE,R174,PROP,read,sha,save,zg
import sys
import numpy as np
from scipy.stats import wasserstein_distance
sys.path[:0]=[str(PROP),str(R174)]
from paired_api import predict
from intact_only import controls
from paired_points import decode
from proposals import nom
from study import components,get_lock,output,parents
from mechanism import initial_score
from vertices import targets

def shuffle(wets,provided):
    policy,gaps,heads=get_lock();cells=components(wets,parents(),gaps,heads);share=read(PROP/'paired_point_lock.json')['share'];out={}
    for w,c in zip(wets,cells,strict=True):
        pm,ph=output(c,w['wet_prec']);c['parent_out']=(pm,ph);src=provided[w['case']]
        if not src:raise ValueError('unmatched control')
        ix=np.flatnonzero(~c['old_allowed']);extra=c['m'][ix[np.argsort(-initial_score(c,policy)[ix],kind='stable')]]
        v=np.concatenate([z['ms2_mzs'] for z in src]);h=np.concatenate([z['ms2_normalized_intensities'] for z in src])
        new,_,_=nom((v,h,np.zeros(len(v),int)),None,c['m'],w['wet_prec'])
        take=min(len(extra),len(new),32);roster=np.sort(np.r_[c['old'],extra[:len(extra)-take],new[:take]])
        prior=np.zeros(len(roster));j=np.searchsorted(roster,pm);np.testing.assert_array_equal(roster[j],pm);prior[j]=ph
        cur=list(map(float,w['program'].split('|')))
        weights=[1/(1+wasserstein_distance(cur,list(map(float,z['program'].split('|'))))/20) for z in src]
        sig=np.average([targets(roster,np.asarray(z['ms2_mzs']),np.asarray(z['ms2_normalized_intensities'])) for z in src],weights=weights,axis=0)
        c['test_shuffled_arrays']=(roster,prior,sig);m,h=decode(c,'test_shuffled_arrays',share);out[w['case']]=[m.tolist(),h.tolist()]
    return out
def main():
    lock=read(HERE/'selection_lock.json')
    # The prediction process reads inputs and hashes only. No held intensity or label bytes.
    for f in ['forecast.py','wet.json.gz','companions.json.gz','shuffled.json.gz']:assert sha(HERE/f)==lock['local'][f]
    assert all(sha(PROP/n)==v for n,v in lock['proposal'].items())
    raw=read(HERE/'wet.json.gz');obs=read(HERE/'companions.json.gz');sh=read(HERE/'shuffled.json.gz')
    predictions=predict(raw,obs,R174);cc=controls(raw,obs,predictions,R174)
    wets=[dict(w,wm=np.array(w['wm']),ww=np.array(w['ww']),group=('measured_identifier',w['key'])) for w in raw]
    expected={w['case']:[s for s in obs if s['molecule_id']==w['key']] for w in raw}
    auth=shuffle(wets,expected);decoy=shuffle(wets,sh)
    for row in predictions:
        case=row['case'];assert row['observed_intact_companions']
        np.testing.assert_allclose(row['mz'],auth[case][0],atol=1e-8,rtol=0)
        np.testing.assert_allclose(row['height'],auth[case][1],atol=1e-8,rtol=0)
        row.update(direct=cc[case]['closest_intact_only'],weighted_direct=cc[case]['weighted_intact_only'],shuffled=decoy[case])
    assert len(predictions)==len(raw)
    zg(HERE/'predictions.json.gz',predictions)
    save(HERE/'forecast_lock.json',dict(selection=sha(HERE/'selection_lock.json'),forecasts=sha(HERE/'predictions.json.gz'),queries=len(predictions)))
if __name__=='__main__':main()
