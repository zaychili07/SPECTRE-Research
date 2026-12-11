"""After feature locking, measure physicochemical and isomer discrimination on AP/AQ development only."""
import argparse
from pathlib import Path

import numpy as np
from common162 import BASE, identity, read, save, sha
from contrast168 import HERE, chemistry

PANELS={
    'AP':BASE/'spectre166/panel',
    'AQ':BASE/'spectre166/external/full_panel',
}

def evaluate_rank(scores,target,considered):
    # Rank and pairwise accuracy integrate uniformly over exact ties, including a fractional top-25 outcome.
    selected=np.asarray(scores[considered])
    target_scores=scores[target]
    greater=int(np.sum(selected>target_scores))
    equal=int(np.sum(selected==target_scores))
    lower=len(selected)-greater-equal
    upper_ranks=np.arange(greater+1,greater+equal+1)
    return dict(n=len(selected),mrr25=float(np.mean(np.where(upper_ranks<=25,1./upper_ranks,0))),
                top1=float(greater==0)/equal,first_possible=greater+1,
                pairwise=(lower+.5*(equal-1))/(len(selected)-1) if len(selected)>1 else None)

def audit(which,feature_root):
    origin=PANELS[which]
    folder=feature_root/which
    manifest=read(folder/'manifest.json')
    gold=read(origin/'answers.json')
    rows=[]
    for case,obs in sorted(gold.items()):
        p=folder/(case+'.npz')
        if manifest['files'].get(case)!=sha(p):raise RuntimeError('Development features changed')
        targets={identity(s) for s in obs['smiles']}
        with np.load(p) as z:
            sm=z['sm'];s=z['score']
        ids=[identity(v) for v in sm]
        idx=[i for i,v in enumerate(ids) if v in targets]
        if len(idx)>1:raise ValueError('Equivalent candidates survived pool deduplication')
        if not idx:
            rows.append(dict(case=case,reachable=False));continue
        j=idx[0];form=chemistry(str(sm[j]))[2];formula=np.array([chemistry(str(v))[2] for v in sm])
        fam=formula==form
        rows.append(dict(case=case,reachable=True,incumbent_rank=j+1 if j<25 else 0,
                         slate=evaluate_rank(s,j,np.ones(len(s),bool)),same_formula=evaluate_rank(s,j,fam)))
    reachable=[r for r in rows if r['reachable']];duplicates=[r for r in reachable if r['same_formula']['n']>1]
    def matrix(rs,col):
        means={f:float(np.mean([r[col][f] for r in rs])) for f in ('n','mrr25','top1','pairwise') if rs and all(r[col][f] is not None for r in rs)}
        sizes=[r[col]['n'] for r in rs]
        means['median_size']=float(np.median(sizes)) if sizes else None
        means['minimum_size']=int(np.min(sizes)) if sizes else None
        means['maximum_size']=int(np.max(sizes)) if sizes else None
        return means
    return dict(n=len(rows),reachable=len(reachable),same_formula_competitor_queries=len(duplicates),
                unconditional_raw_mrr25=sum(r['slate']['mrr25'] for r in reachable)/len(rows),
                full_physical_when_reachable=matrix(reachable,'slate'),within_genuine_isomers=matrix(duplicates,'same_formula'),
                source_mask=manifest['masked_sha256'],sealed_feature_sha=sha(folder/'manifest.json'),rows=rows)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('feature_root',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
    study={k:audit(k,a.feature_root) for k in PANELS}
    save(a.out,dict(development_only=True,uses_true_formula_for_diagnostic_only=True,panels=study))
    for tag,d in study.items():print(tag,{k:v for k,v in d.items() if k not in ('rows','source_mask','sealed_feature_sha')})
