"""Compare candidate evidence with candidate-specific close structural rivals."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from rank_isotopes import D,load,dump,put,get,getexternal,sha,rank,summary
POP=np.unpackbits(np.arange(256,dtype='u1')[:,None],axis=1).sum(axis=1)
STRENGTHS=(0.,.25,.5,1.,2.)
def subfeatures(raw,nbr):
    a=[]
    for i,ns in enumerate(nbr):
        if len(ns)<4:a.append(0.);continue
        vv=raw[ns];h=((vv<raw[i]).sum(axis=0)+.5*(vv==raw[i]).sum(axis=0)+1)/(len(ns)+2)
        a.append(float(np.median(np.log(h/(1-h)))))
    return np.array(a)
def extraction(project):
    from rdkit import Chem,RDLogger
    from rdkit.Chem import rdMolDescriptors
    from functools import lru_cache
    from common162 import cases
    from rank import arrays,WATER
    @lru_cache(None)
    def formula(s):return rdMolDescriptors.CalcMolFormula(Chem.MolFromSmiles(s),separateIsotopes=True)
    RDLogger.DisableLog('rdApp.*')
    original=load('head_inputs.json.gz');data={}
    coeff=getexternal(project/'spectre169/slates/verified.json')['opposite_panel_coef']
    for t,folder in [('AP','spectre166/panel'),('AQ','spectre166/external/full_panel')]:
        for q,qs in cases(project/folder/'masked.parquet').items():
            file=project/'spectre168/pools/broad'/t/(q+'.npz')
            with np.load(file) as b:
                p,x=arrays(b,any(r['adduct'] in WATER for r in qs));s=p+x@np.array(coeff[t])
                h=np.argsort(-s,kind='stable')[:100];sm=b['sm'][h].tolist()
            assert sm==original[q]['smiles']
            src=sha(file)
            with np.load(project/'spectre169/reference/fp'/t/(q+'.npz')) as f:
                assert str(f['source'])==src;fp=f['fp'][h]
            with np.load(project/'spectre169/fragment'/t/(q+'.npz')) as f:
                assert str(f['source'])==src;a=f['score'][h]
            with np.load(project/'spectre169/reference/scores'/t/(q+'.npz')) as f:
                assert str(f['source_sha256'])==src and list(f['sm'][h])==sm;b=f['x'][h,list(f['columns']).index('ref_formula_contrast')]
            with np.load(project/'spectre170/champion/scores'/t/(q+'.npz')) as f:
                assert str(f['source_sha256'])==src;c=f['x'][h,0]
            raw=np.stack([a,b,c],1)
            if not np.isfinite(raw).all():raise ValueError('nonfinite channel '+q)
            form=np.asarray([formula(v) for v in sm]);groups=[];near=[];shuffled=[]
            rng=np.random.default_rng(int.from_bytes(hashlib.sha256(('nbr'+q).encode()).digest()[:8],'little'))
            for i in range(len(fp)):
                ids=np.where((form==form[i])&(np.arange(len(fp))!=i))[0];groups.append(ids)
                overlap=POP[fp[i]&fp[ids]].sum(1);union=POP[fp[i]|fp[ids]].sum(1)
                sim=overlap/np.maximum(1,union)
                near.append(ids[np.lexsort((ids,-sim))[:8]])
                shuffled.append(rng.permutation(ids)[:8])
            score=subfeatures(raw,near)
            data[q]=dict(raw=raw.tolist(),local=score.tolist(),global_score=subfeatures(raw,groups).tolist(),
                random=subfeatures(raw,shuffled).tolist(),comparator_count=[len(v) for v in near],
                formula=form.tolist(),neighbors=[v.tolist() for v in near],all_neighborhoods=[v.tolist() for v in shuffled])
    dump('neighborhood_inputs.json.gz',data)

def ordering(q,row,base,w,mode):
    raw=np.asarray(row['raw']);criterion=np.array(row['local'])
    if mode=='global':criterion=np.array(row['global_score'])
    if mode=='random':criterion=np.array(row['random'])
    if mode=='permuted':
        rng=np.random.default_rng(int.from_bytes(hashlib.sha256(('slot'+q).encode()).digest()[:8],'little'))
        ix=rng.permutation(len(criterion));criterion=criterion[ix];raw=raw[ix]
    order=np.argsort(-(np.asarray(base['parent'])+w*criterion),kind='stable')
    if order[0]!=0 and np.sum(raw[order[0]]>raw[0])<2:
        order=np.r_[0,order[order!=0]]
    return order

def evaluate(project):
    data=load('neighborhood_inputs.json.gz');base=load('head_inputs.json.gz');gold=get('historical_outcomes.json')
    for q,r in data.items():
        np.testing.assert_allclose(subfeatures(np.array(r['raw']),r['neighbors']),r['local'])
    fits={};weight={}
    for t in ['AP','AQ']:
        qs=sorted(q for q in data if q[:2]==t)
        curve={w:summary([rank(base[q],ordering(q,data[q],base[q],w,'local'),gold[q]) for q in qs]) for w in STRENGTHS}
        good=[w for w in STRENGTHS if curve[w]['first']>=curve[0]['first'] and curve[w]['top3']>=curve[0]['top3']]
        weight['AP' if t=='AQ' else 'AQ']=max(good,key=lambda w:(curve[w]['mrr'],-w))
        fits[t]={str(w):v for w,v in curve.items()}
    modes=('parent','local','fixed_one','global','random','permuted')
    orders={k:{} for k in modes};ranks={k:{} for k in modes}
    for q,r in data.items():
        for m in modes:
            w=0 if m=='parent' else 1 if m=='fixed_one' else weight[q[:2]]
            o=ordering(q,r,base[q],w,m);orders[m][q]=[base[q]['smiles'][j] for j in o[:25]]
            ranks[m][q]=rank(base[q],o,gold[q])
    dump('neighborhood_predictions.json.gz',orders)
    put('neighborhood_prediction_lock.json',dict(inputs=sha(D/'neighborhood_inputs.json.gz'),predictions=sha(D/'neighborhood_predictions.json.gz'),
        protocol=sha(D/'neighborhood_protocol.md'),opposite_panel_weights=weight))
    if project:
        from grade162 import official
        scores={}
        for t,folder in [('AP','spectre166/panel'),('AQ','spectre166/external/full_panel')]:
            truths=getexternal(project/folder/'answers.json');qs=sorted(q for q in data if q[:2]==t)
            scores[t]={m:official(qs,truths,orders[m]) for m in modes}
        put('neighborhood_organizer.json',scores)
    org=get('neighborhood_organizer.json');out={};oracle={};changes={}
    for t in ['AP','AQ']:
        qs=sorted(q for q in data if q[:2]==t)
        out[t]={m:summary([ranks[m][q] for q in qs]) for m in modes}
        for m in modes:assert abs(out[t][m]['mrr']-org[t][m])<1e-9
        def rr(r):return 1/r if 0<r<=25 else 0.
        def maximum(q):
            return max(rr(rank(base[q],ordering(q,data[q],base[q],w,'local'),gold[q])) for w in STRENGTHS)
        oracle[t]=dict(best_per_query=float(np.mean([maximum(q) for q in qs])),possible_gains=sum(maximum(q)>rr(ranks['parent'][q]) for q in qs))
        changes[t]={m:[dict(query=q,before=ranks['parent'][q],after=ranks[m][q]) for q in qs if ranks['parent'][q]!=ranks[m][q]] for m in modes}
    delta={t:out[t]['local']['mrr']-out[t]['parent']['mrr'] for t in out}
    gates=dict(mean_gain=sum(delta.values())/2>=.05,AQ_gain=delta['AQ']>=.025,no_AP_decline=delta['AP']>=0,
        early_gain=any(sum(v['local'][k]-v['parent'][k] for v in out.values())>0 for k in ('first','top3')))
    result=dict(scores=out,delta=delta,weights=weight,training_curves=fits,oracle=oracle,rank_changes=changes,
        ranks=ranks,gates=gates,passed=all(gates.values()))
    put('neighborhood_results.json',result)
    print('scores',out,'oracle',oracle,'grades',gates)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('command',choices=('project','replay'));p.add_argument('project',type=Path,nargs='?');a=p.parse_args()
    if a.command=='project':extraction(a.project)
    evaluate(a.project)
