"""Trace recurring fragment doublets to cut-specific halogen retention and grade fixed historical slates."""
import argparse,csv,gzip,hashlib,json
from collections import Counter
from functools import lru_cache
from pathlib import Path
import numpy as np
from isotopes import D
PROTON=1.007276466621
H=1.00782503223
WATER=18.010564684
def get(name):return json.loads((D/name).read_text())
def put(name,v):(D/name).write_text(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(name,x):
    with gzip.GzipFile(str(D/name),'wb',mtime=0) as f:f.write(json.dumps(x,separators=(',',':')).encode())
def load(name):return json.load(gzip.open(D/name))
@lru_cache(20000)
def masses(sm):
    from rdkit import Chem
    if '.' in sm:return ()
    mol=Chem.MolFromSmiles(sm)
    if not mol or Chem.GetFormalCharge(mol)!=0:return ()
    table=Chem.GetPeriodicTable()
    n=mol.GetNumAtoms();a=[];graph=[[] for _ in range(n)]
    for atom in mol.GetAtoms():
        el=atom.GetAtomicNum();isotope=atom.GetIsotope();mass=table.GetMassForIsotope(el,isotope) if isotope else table.GetMostCommonIsotopeMass(el)
        a.append([mass+atom.GetTotalNumHs()*H,int(el in (17,35)),int(el==8)])
    a=np.asarray(a);total=a.sum(axis=0)
    if not total[1]:return ()
    for bond in mol.GetBonds():
        i,j=bond.GetBeginAtomIdx(),bond.GetEndAtomIdx();graph[i].append(j);graph[j].append(i)
    ions=set()
    for bond in mol.GetBonds():
        if bond.IsInRing() or bond.GetBondType()!=Chem.BondType.SINGLE:continue
        i,j=bond.GetBeginAtomIdx(),bond.GetEndAtomIdx();todo=[i];seen={i}
        while todo:
            curr=todo.pop()
            for u in graph[curr]:
                if (curr==i and u==j) or u in seen:continue
                seen.add(u);todo.append(u)
        left=a[list(seen)].sum(axis=0)
        for m,nh,no in (left,total-left):
            for shift in (-1,0,1):ions.add((round(m+shift*H+PROTON,7),int(nh>0),int(no>0)))
    return tuple(sorted(ions))
def features(sm,rec):
    ions=masses(sm);result=np.zeros((3,2),float)
    if not ions:return result
    a=np.array(ions)
    for k,events in enumerate(rec['recurring']):
        for ad,m,w,_ in events:
            tol=max(.0025,9e-6*m)
            nearby=abs(a[:,0]-m)<=tol
            if ad=='[M-H2O+H]+':nearby|=(abs(a[:,0]-WATER-m)<=tol)&(a[:,2]>0)
            result[k,0]+=w*np.any(nearby&(a[:,1]>0))
            result[k,1]+=w*np.any(nearby&(a[:,1]==0))
    return result

def extract(project,r174):
    from rdkit import RDLogger
    from rank import arrays,WATER as WET
    from common162 import cases,read_orders,identity,read
    RDLogger.DisableLog('rdApp.*')
    obs=get('masked_signatures.json')
    coefs=read(project/'spectre169/slates/verified.json')['opposite_panel_coef'];rows={};inputs={};outcomes=getexternal(r174/'inputs/ranking/outcomes.json')
    for panel,dir in [('AP','spectre166/panel'),('AQ','spectre166/external/full_panel')]:
        orig=read_orders(project/'spectre171/results'/panel/'parent.csv')
        for q,sc in cases(project/dir/'masked.parquet').items():
            with np.load(project/'spectre168/pools/broad'/panel/(q+'.npz')) as f:
                pr,x=arrays(f,any(r['adduct'] in WET for r in sc));score=pr+x@np.asarray(coefs[panel])
                ix=np.argsort(-score,kind='stable');sm=f['sm'][ix].tolist()
                assert sm[:25]==orig[q]
            with np.load(r174/'inputs/ranking'/(q+'.npz')) as f:np.testing.assert_array_equal(score[ix],f['score'])
            head=sm[:100];n=len(head);rec=obs[q];F=np.zeros((n,3,2))
            if rec['recurring'][0]:F=np.stack([features(s,rec) for s in head])
            elig=bool(rec['recurring'][0]) and bool(np.any(F[:,0,0]>0))
            support=F[:,0,0]-.5*(F[:,1,0]+F[:,2,0]) if elig else np.zeros(n)
            cand=dict(parent=score[ix][:n].tolist(),smiles=head,features=F.tolist(),support=support.tolist(),
                n_pool=len(sm),eligible=elig)
            rows[q]=cand
    # No judged field is used during the construction of the feature arrays.
    dump('head_inputs.json.gz',rows)
    put('historical_outcomes.json',{q:{'parent_rank':outcomes[q]['parent_rank'],'correct_indices':outcomes[q]['correct_indices']} for q in rows})
def getexternal(p):return json.loads(p.read_text())
def order(r,w,control=None,q=None):
    e=np.asarray(r['support']);parent=np.array(r['parent']);F=np.array(r['features'])
    if control=='permuted':
        rng=np.random.default_rng(int.from_bytes(hashlib.sha256(q.encode()).digest()[:4],'little'));e=e[rng.permutation(len(e))]
    elif control=='positions':
        e=F[:,0,1]-.5*(F[:,1,1]+F[:,2,1]) if r['eligible'] else np.zeros(len(e))
    return np.argsort(-(parent+w*e),kind='stable')
def rank(r,o,g):
    hits=np.flatnonzero(np.isin(o,g['correct_indices']))
    if len(hits):return int(hits[0]+1)
    return g['parent_rank']
def summary(rr):
    return dict(mrr=float(np.mean([1./i if 0<i<=25 else 0 for i in rr])),first=sum(i==1 for i in rr),
        top3=sum(0<i<=3 for i in rr),top25=sum(0<i<=25 for i in rr))
def evaluate(project=None):
    data=load('head_inputs.json.gz');gold=get('historical_outcomes.json');weights=[0,.5,1.,2.]
    cal={};by={}
    for tag in ['AP','AQ']:
        idx=sorted(q for q in data if q[:2]==tag)
        for w in weights:
            rr=[rank(data[q],order(data[q],w),gold[q]) for q in idx];cal[tag,w]=summary(rr)
        base=cal[tag,0]
        good=[w for w in weights if cal[tag,w]['first']>=base['first'] and cal[tag,w]['top3']>=base['top3']]
        by['AQ' if tag=='AP' else 'AP']=max(good,key=lambda w:(cal[tag,w]['mrr'],-w))
    modes=('parent','opposite_panel','fixed_one','permuted','nonhalogen_control')
    orders={k:{} for k in modes};ranks={k:{} for k in modes};panel_results={}
    for q,r in data.items():
        for name in modes:
            coef={'parent':0,'fixed_one':1.,'opposite_panel':by[q[:2]],'permuted':1.,'nonhalogen_control':1.}[name]
            c={'permuted':'permuted','nonhalogen_control':'positions'}.get(name)
            o=order(r,coef,c,q)
            orders[name][q]=[r['smiles'][k] for k in o[:25]]
            ranks[name][q]=rank(r,o,gold[q])
    dump('predictions.json.gz',orders)
    put('prediction_lock.json',dict(inputs=sha(D/'head_inputs.json.gz'),policy=sha(D/'protocol.md'),top25=sha(D/'predictions.json.gz'),opposite_panel_strength=by))
    official={}
    if project:
        from grade162 import official as organizer
        for tag,folder in [('AP','spectre166/panel'),('AQ','spectre166/external/full_panel')]:
            ans=getexternal(project/folder/'answers.json');idx=sorted(q for q in data if q[:2]==tag)
            official[tag]={k:organizer(idx,ans,orders[k]) for k in modes}
        put('organizer_scores.json',official)
    else:official=get('organizer_scores.json')
    indicators={};losses={};oracle={}
    obs=get('masked_signatures.json')
    for tag in ('AP','AQ'):
        idx=sorted(q for q in data if q[:2]==tag)
        def support(q):
            return np.asarray(data[q]['support'])
        panel_results[tag]={}
        for k in modes:
            panel_results[tag][k]=summary([ranks[k][q] for q in idx])
            assert abs(official[tag][k]-panel_results[tag][k]['mrr'])<1e-10
        indicators[tag]=dict(queries=len(idx),with_recurrent_pairs=sum(bool(obs[q]['recurring'][0]) for q in idx),
            total_recurring_pairs=[sum(len(obs[q]['recurring'][k]) for q in idx) for k in range(3)],
            queries_with_matched_halogen_fragment=sum(data[q]['eligible'] for q in idx),
            queries_with_candidate_score_variation=sum(bool(np.ptp(support(q))) for q in idx),
            positive_matched_candidate_memberships=sum(int(np.sum(np.asarray(data[q]['features'])[:,0,0]>0)) for q in idx),
            correct_current_top100_having_positive_match=sum(any((j<100 and np.asarray(data[q]['features'])[j,0,0]>0) for j in gold[q]['correct_indices']) for q in idx),
            correct_current_top100_having_net_positive=sum(any(j<100 and support(q)[j]>0 for j in gold[q]['correct_indices']) for q in idx),
            correct_current_top100=sum(0<gold[q]['parent_rank']<=100 for q in idx))
        def rr(k):return 1/k if 0<k<=25 else 0
        # Exact upper envelope for a single query-specific nonnegative strength in an intentionally permissive [0,+infinity) range.
        # The rank of a correct contender can change only at pairwise score crossings with it.
        candidates={}
        for q in idx:
            r=data[q];e=support(q);p=np.asarray(r['parent']);relevant=[j for j in gold[q]['correct_indices'] if j<len(e)]
            cs=[0.]
            for j in relevant:
                a=np.flatnonzero(e[j]!=e)
                t=(p[a]-p[j])/(e[j]-e[a])
                cs.extend(float(x) for x in t if x>0)
            edges=np.unique(cs);query_w=np.unique(np.r_[edges,(edges[:-1]+edges[1:])/2,edges[-1]+1])
            best=max((rr(rank(r,order(r,w),gold[q])) for w in query_w),default=rr(gold[q]['parent_rank']))
            candidates[q]=best
        oracle[tag]=dict(parent_mrr=panel_results[tag]['parent']['mrr'],best_individual_nonnegative_strength_mrr=float(np.mean(list(candidates.values()))),
            queries_any_positive_gain=sum(v>rr(gold[q]['parent_rank'])+1e-12 for q,v in candidates.items()),
            gains={q:round(v-rr(gold[q]['parent_rank']),9) for q,v in candidates.items() if v>rr(gold[q]['parent_rank'])+1e-12})
        losses[tag]={m:[dict(query=q,before=ranks['parent'][q],after=ranks[m][q]) for q in idx if ranks[m][q]!=ranks['parent'][q]] for m in modes}
    delta={t:panel_results[t]['opposite_panel']['mrr']-panel_results[t]['parent']['mrr'] for t in panel_results}
    checks=dict(mean_gain=(delta['AP']+delta['AQ'])/2>=.05,AQ_gain=delta['AQ']>=.025,no_AP_decline=delta['AP']>=0,
       pooled_early_gain=any(sum(v['opposite_panel'][k]-v['parent'][k] for v in panel_results.values())>0 for k in ('first','top3')))
    decision=dict(panel_results=panel_results,selected=by,coefficient_fit={t:{str(w):cal[t,w] for w in weights} for t in ('AP','AQ')},
        observability=indicators,oracle=oracle,changes=losses,ranks=ranks,checks=checks,passed=all(checks.values()))
    put('results.json',decision);print(json.dumps({k:decision[k] for k in ('panel_results','selected','oracle','observability','checks')},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=('project','replay'));p.add_argument('project',type=Path,nargs='?');p.add_argument('r174',type=Path,nargs='?');a=p.parse_args()
    if a.mode=='project':extract(a.project,a.r174)
    evaluate(a.project)
