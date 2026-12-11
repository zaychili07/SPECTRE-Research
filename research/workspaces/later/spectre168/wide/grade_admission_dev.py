from functools import lru_cache
from common162 import read_orders,read,save,official_metric
from grade162 import correct,official
from score import SPLITS,HERE
for f in ('canonicalize_smiles_to_ik14','heavy_atom_composition'):
    setattr(official_metric,f,lru_cache(90000)(getattr(official_metric,f)))
summary={}
for name in ('AP','AQ'):
    g=read(SPLITS[name][0]/'answers.json')
    ids=sorted(g); base=read_orders(HERE/name/'baseline.csv');selected=read_orders(HERE/name/'admission.csv')
    def rank(seq):
        return {c:next((j for j,m in enumerate(seq[c],1) if correct(g[c],m)),0) for c in ids}
    b=rank(base);r=rank(selected)
    summary[name]=dict(mrr=official(ids,g,selected),old=official(ids,g,base),top25=sum(v!=0 for v in r.values()),first=sum(v==1 for v in r.values()),gained=[i for i in ids if r[i] and not b[i]],lost=[i for i in ids if b[i] and not r[i]],changes={i:[b[i],r[i]] for i in ids if b[i]!=r[i]})
save(HERE/'admission_development.json',summary);print(summary)
