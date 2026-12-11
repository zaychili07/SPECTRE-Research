"""Rebuild full AP/AQ candidate rankings and compare all per-panel scores with the organizer."""
from pathlib import Path
import json,hashlib
import numpy as np
HERE=Path(__file__).resolve().parent


def replay(folder,arms,meta_name,data_name,lock_name):
    data=json.loads((folder/meta_name).read_text())
    lock=json.loads((folder/lock_name).read_text())
    for name,ck in lock.items():
        if hashlib.sha256((folder/(name+'.csv')).read_bytes()).hexdigest()!=ck:raise ValueError('Changed top 25 '+name)
    out={};stats={}
    for q,d in data['meta'].items():
        z=np.load(folder/data_name/(q+'.npz'))['deltas']; assert len(z)==len(arms)
        target=set(d['true_positions']);values={}
        for name,v in zip(arms,z):
            p=np.argsort(-(v-np.log(np.arange(1,len(v)+1))),kind='stable')
            values[name]=next((i for i,k in enumerate(p,1) if k in target),0)
        out[q]=values
    for tag in ['AP','AQ']:
        stats[tag]={}
        for name in arms:
            ranks=np.array([r[name] for q,r in out.items() if q.startswith(tag)]);ok=(ranks>0)&(ranks<=25)
            m=float((1/ranks[ok]).sum()/len(ranks))
            if abs(m-data['organizer'][tag][name])>1e-12:raise ValueError('Organizer disagrees')
            stats[tag][name]=dict(mrr25=m,first=int(sum(ranks==1)),top3=int(sum((ranks>0)&(ranks<=3))),top25=int(sum(ok)))
    (folder/'molecular_results.json').write_text(json.dumps(dict(panels=stats,ranks=out),indent=2))
    return stats


if __name__=='__main__':
    print(replay(HERE/'ordinary',['parent','R171','R174','R174_read40'],'inputs.json','data','lock.json'))
    print(replay(HERE/'parity',['parent','R171_consensus','R174_consensus','R171_both','R174_both'],'ordinary_inputs.json','ordinary_data','orders_lock.json'))
