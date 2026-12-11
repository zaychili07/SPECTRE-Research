"""Audit public source-connectivity aliases, measured spectral copies and scaffold uncertainty."""
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
from rdkit import Chem,RDLogger
from rdkit.Chem.Scaffolds import MurckoScaffold
from np_study import HERE,PROJECT,get,save
from profile_features import aggregate
from reference import peaks

def measured_key(mz,wt,p):
    mz,wt=peaks(mz,wt,p)
    if len(wt)<3:return
    keep=np.argsort(-wt,kind='stable')[:10]
    keep=keep[np.argsort(mz[keep],kind='stable')]
    return (tuple(np.rint(mz[keep]*100).astype(int)),tuple(np.rint(wt[keep]/max(wt)*100).astype(int)))

def main():
    RDLogger.DisableLog('rdApp.*')
    obs=get(HERE/'np_inputs.json.gz');truth=get(HERE/'np_labels.json.gz')
    frozen=set(np.load(HERE.parent/'profile/profile_model.npz')['conditions'])
    cases=defaultdict(list);byid={}
    for q,rows in obs.items():
        for i,row in enumerate(rows):
            p=row['precursor_mz']
            sig=measured_key(row['ms2_mzs'],row['ms2_normalized_intensities'],p)
            if sig:
                cases[sig].append((q,i,p))
    allp=np.array(sorted(p for group in cases.values() for q,i,p in group));hits=defaultdict(set)
    def nearby(prec):
        pos=np.searchsorted(allp,prec)
        return (abs(prec-allp[np.clip(pos-1,0,len(allp)-1)])<=.02)|(abs(prec-allp[np.clip(pos,0,len(allp)-1)])<=.02)
    def check(name,mz,wt,p):
        sig=measured_key(mz,wt,p)
        for q,i,t in cases.get(sig,()):
            if abs(t-p)<=.02:hits[name].add((q,i))
    z=np.load(PROJECT/'spectre168/wide/bank.npz');auth=set(z['keys'])
    ds=pq.ParquetFile(PROJECT/'spectre163/work/measured.parquet')
    aliases=set()
    for b in ds.iter_batches(batch_size=1024,columns=['key','keys'],use_threads=False):
        aliases.update(a for row in b.to_pylist() if row['key'] in auth for a in row['keys'])
    alias_hits=[q for q,y in truth.items() if y['raw'] in aliases]
    p=z['prec'];m=z['mz'];w=z['wt']
    for i in np.flatnonzero(nearby(p)):check('R170',m[i],w[i],p[i])
    print('audited R170 aliases and reference scans',len(aliases),len(hits['R170']),flush=True)
    train_profile=get(HERE.parent/'profile/training_profile.json.gz')
    profiles=defaultdict(list)
    def group_key(sig,values):
        return (sig,tuple(np.rint(np.array(values)*1e5).astype(int)))
    for ref_key,sig,values in train_profile['training']:
        if sig in frozen:
            profiles[group_key(sig,values)].append(ref_key)
    matched_profiles=[]
    obs_profiles=0
    for q,rows in obs.items():
        for sig,values in aggregate(rows).items():
            if sig not in frozen:
                continue
            obs_profiles+=1
            same=profiles.get(group_key(sig,values),[])
            if same:
                matched_profiles.append(dict(query=q,signature=sig,commercial_keys=same))
    scaffolds=defaultdict(list)
    for q,y in truth.items():
        sc=MurckoScaffold.MurckoScaffoldSmiles(mol=Chem.MolFromSmiles(y['smiles'][0]),includeChirality=False)
        scaffolds[sc or 'acyclic'].append(q)
    import json
    results=json.loads((HERE/'np_result.json').read_text())['cases']
    rng=np.random.default_rng(175);idx=rng.integers(len(scaffolds),size=(8000,len(scaffolds)))
    sizes=np.array(list(map(len,scaffolds.values())))
    intervals={}
    for a,b in [('source','parent'),('parent_profile','parent'),('source_profile','source')]:
        group=[]
        for ids in scaffolds.values():
            delta=0
            for q in ids:
                ra,rb=(results[q]['ranks'][f] for f in (a,b));delta+=(1/ra if ra else 0)-(1/rb if rb else 0)
            group.append(delta)
        val=np.array(group)[idx].sum(1)/sizes[idx].sum(1)
        intervals[a+' minus '+b]=np.quantile(val,[.025,.975]).tolist()
    save(HERE/'exposure.json',dict(r170_reference_molecules=len(auth),r170_source_aliases=len(aliases),raw_source_alias_matches=sorted(alias_hits),
        comparable_np_scans=sum(map(len,cases.values())),compared_r170_scans=int(nearby(p).sum()),compared_r175_profiles=sum(len(v) for v in profiles.values()),compared_np_profiles=obs_profiles,
        r170_copies=sorted(hits['R170']),r175_equal_aggregated_six_channel_profiles=matched_profiles,scaffold_count=len(scaffolds),
        acyclic_count=len(scaffolds.get('acyclic',())),largest_scaffold=max(sizes).item(),scaffold_cluster_95=intervals))
if __name__=='__main__':main()
