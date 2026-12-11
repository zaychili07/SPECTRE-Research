"""Fixed water-loss admission experiment; case identities and known answers are excluded from ranking."""
import argparse
import numpy as np
from common162 import read,save,sha,write_orders
from hydration import HERE

PROTOCOLS=('incumbent','rerank_parent','rerank_full','rerank_residual','admit_parent','admit_full','admit_residual','tail_full')
CALIBRATION=read(HERE/'calibration.json')['weights']

def linear(x,arm):
    model=CALIBRATION[arm]
    return (x[:,model['columns']]/model['scale'])@np.array(model['coef'])

def orders(x,ranks):
    ids=np.flatnonzero(ranks['head_rank']);ids=ids[np.argsort(ranks['head_rank'][ids],kind='stable')]
    assert len(ids)==25
    result={a:ids.copy() for a in PROTOCOLS}
    if not np.any(x):return result
    head=ranks['head_rank'];raw_rank=np.arange(len(head))
    parent=linear(x,'parent');full=linear(x,'all')
    evidence={'parent':parent,'full':full,'residual':full-parent}
    broad=np.zeros(len(head))
    for name in ('forward_rank','blend_rank','native_rank'):
        q=ranks[name];broad+=1/np.where(q>0,1.+q,np.inf)
    broad/=3
    incumbent=np.divide(1.,head,out=np.zeros(len(head)),where=head!=0)
    prior=np.log(np.maximum(.0001,incumbent+.2*broad))
    for arm,scores in evidence.items():
        within=-np.log(head[ids])+scores[ids]
        result['rerank_'+arm]=ids[np.argsort(-within,kind='stable')]
        result['admit_'+arm]=np.lexsort((raw_rank,-(prior+scores)))[:25]
    outside=np.flatnonzero(head==0)
    if len(outside):
        proposal=outside[np.argsort(-(full[outside]+np.log(.005+broad[outside])),kind='stable')[:3]]
        result['tail_full']=np.r_[ids[:-len(proposal)],proposal]
    return result

def export(panel,augmented):
    pools=HERE.parent/'pools';features=HERE/'features';out=HERE/'orders'
    if augmented:pools=pools/'augmented';features=features/'augmented';out=out/'augmented'
    out=out/panel;out.mkdir(exist_ok=True,parents=True);data={a:{} for a in PROTOCOLS};seen={}
    for p in sorted((pools/panel).glob(f'{panel}[0-9][0-9][0-9].npz')):
        feat=features/panel/p.name
        with np.load(p) as z,np.load(feat) as f:
            sm=z['sm'];assert np.array_equal(sm,f['sm'])
            for a,idx in orders(f['x'],z).items():data[a][p.stem]=sm[idx].tolist()
        seen[p.name]=[sha(p),sha(feat)]
    assert len(seen)==48
    for a,v in data.items():write_orders(out/(a+'.csv'),v)
    save(out/'lock.json',dict(panel=panel,augmented=augmented,blind_files=seen,weights=sha(HERE/'weights.npz'),code=sha(__file__),
                             calibration=sha(HERE/'calibration.json'),rankings={a:sha(out/(a+'.csv')) for a in data}))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('panel');p.add_argument('--augmented',action='store_true')
    a=p.parse_args();export(a.panel,a.augmented)
