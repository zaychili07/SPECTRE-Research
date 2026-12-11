"""A posteriori AP/AQ ablations for the already committed secondary model.

These diagnostics make no selection and use no external grades. They partition
the held-panel change into source rank, physical feature and slate-width effects.
"""
import numpy as np
from scipy.optimize import minimize
from scipy.special import logsumexp,softmax
from common162 import read,save,sha
from build import SPECS
from features import HERE
from rank import arrays,WATER
from common162 import cases,identity


def load(tag):
    panel=SPECS[tag][0];q=cases(panel/'masked.parquet');g=read(panel/'answers.json')
    rows=[]
    for name,measurements in q.items():
        with np.load(HERE/tag/(name+'.npz')) as f:
            prior,x=arrays(f,any(r['adduct'] in WATER for r in measurements))
            keys=f['key'];target=np.zeros(len(keys),bool)
            pos=np.flatnonzero(keys==g[name]['key'])
            if len(pos):
                gold=set(identity(s) for s in g[name]['smiles']);sm=f['sm']
                target[pos]=[identity(str(sm[i])) in gold for i in pos]
            rows.append((prior,x,keys,target,f['augmented']))
    return rows,set(v['key'] for v in g.values())


def weights(train,exclude,columns):
    examples=[]
    for prior,x,keys,positive,aug in train:
        keep=~np.isin(keys,list(exclude));hits=positive[keep]
        if hits.any():examples.append((prior[keep],x[keep][:,columns],hits))
    def fn(w):
        loss=.09*np.dot(w,w);grad=.18*w
        for p,x,y in examples:
            s=p+x@w;loss+=(logsumexp(s)-logsumexp(s[y]))/len(examples)
            grad+=(softmax(s)@x-softmax(s[y])@x[y])/len(examples)
        return loss,grad
    opt=minimize(fn,np.zeros(len(columns)),jac=True,method='L-BFGS-B')
    if not opt.success:raise RuntimeError(opt.message)
    return opt.x


def stats(ranks):
    return dict(n=len(ranks),mrr25=float(np.mean([1/r if r else 0 for r in ranks])),
                top1=sum(r==1 for r in ranks),top25=sum(r>0 for r in ranks))


def main():
    d={t:load(t) for t in ('AP','AQ')};s={}
    policy=read(HERE/'policy.json')
    for train,test in [('AQ','AP'),('AP','AQ')]:
        train_rows=d[train][0];test_rows,exclude=d[test];trials={}
        for name,ix in [('full_fitted',list(range(10))),('source_only_fitted',[0,1,2,8]),('physical_only_fitted',list(range(3,10)))]:
            w=weights(train_rows,exclude,ix);ranks={k:[] for k in ('union','same_280','head_membership')}
            beyond_molecules=0;outside_in_top25=0
            for p,x,keys,target,aug in test_rows:
                scores=p+x[:,ix]@w;order=np.argsort(-scores,kind='stable')
                beyond_molecules+=int(np.any(target[order[:25]] & ~aug[order[:25]]))
                outside_in_top25+=int(np.count_nonzero(~aug[order[:25]]))
                for k,filt in [('union',order),('same_280',order[aug[order]]),('head_membership',order[order<25])]:
                    pos=np.flatnonzero(target[filt[:25]])
                    ranks[k].append(int(pos[0])+1 if len(pos) else 0)
            trials[name]={k:stats(v) for k,v in ranks.items()}
            trials[name]['beyond_280']=dict(queries_with_true_beyond_280_in_top25=beyond_molecules,extra_candidates_in_top25_slots=outside_in_top25,per_query_correct_rank_changed=sum(a!=b for a,b in zip(ranks['union'],ranks['same_280'])))
        for ours,official in [('full_fitted','physical_and_sources/full'),('physical_only_fitted','physics/full')]:
            if abs(trials[ours]['union']['mrr25'] - policy['development_metrics'][test][official]['mrr'])>1.e-12:
                raise RuntimeError('Previously frozen fit does not reproduce')
        s[test]=trials
    save(HERE/'development_attribution.json',dict(role='Postcommit AP/AQ diagnostic only. No changes to frozen ranks.',policy_sha256=sha(HERE/'policy.json'),code_sha256=sha(__file__),results=s))
    print(s,flush=True)


if __name__=='__main__': main()
