"""Assemble and independently replay the five-route secondary evidence ZIP."""
import argparse
import csv
import hashlib
import io
import json
import math
import os
import re
from collections import Counter
import tempfile
import types
import zipfile
from fractions import Fraction
from functools import lru_cache
from pathlib import Path

TAGS=('AR','AS','AT')
METRIC='c61d163f1bb768313fd0863822952f035f343924f37e3f5e4b5883ccef7e6201'
WATER={'[M-H2O+H]+','[M-2H2O+H]+','[M-H2O-H]-'}
ATOM_TOKENS=re.compile(r'\[[^\]]+\]|Br|Cl|[A-Za-z*]')
BRACKET_ATOM=re.compile(r'\[\d*(\*|[A-Z][a-z]?|se|as|[bcnops])')
ORGANIC={'B','C','N','O','P','S','F','I','Cl','Br','c','n','o','s','p','b','*'}
HERE=Path(__file__).resolve().parent


def digest(b):return hashlib.sha256(b).hexdigest()
def encode(obj):return (json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n').encode()
def require(ok,message):
    if not ok:raise ValueError(message)
def same(x,y):return math.isclose(x,y,rel_tol=0,abs_tol=1e-12)


def build(output,tags=TAGS):
    from judge import BASE,panel,read,sha
    items={};B=HERE.parent/'pools/broad';sec=HERE/'secondary'
    def store(member,path,expected=None):
        b=path.read_bytes();require(expected is None or digest(b)==expected,'Changed '+str(path));items[member]=b
    store('archive_secondary.py',Path(__file__));store('README.md',HERE/'SECONDARY_REPLAY.md')
    store('methods/organizer_metric.py',BASE/'spectre148/prior147/reference/official_metric.py',METRIC)
    for name in ('primary_registration.json','secondary_registration.json','secondary.py','verify_secondary.py','compare_secondary.py','judge.py'):
        store('methods/'+name,HERE/name)
    for name in ('protocol.json','ranking_protocol.json','secondary_prelock.json','policy.json','extract.py','features.py','bridge.cpp','bridge.so','rank.py'):
        store('fitted/'+name,B/name)
    for name in ('source_receipt.json','source_mix.json','source_mix.py','selection_verification.json','secondary_fit_overlap.json','fit_overlap_after.json','README.md','protocol.json','verify_selection.py','fit_exposure.py','secondary_fit_check.py'):
        store('selection/'+name,HERE/'availability'/name)
    for tag in tags:
        d=sec/tag;p=HERE/'results'/tag;dataset,base,_=panel(tag);s=read(d/'scorecard.json');l=read(d/'lock.json');root=tag+'/'
        primary=read(p/'scorecard.json');pl=read(p/'lock.json');sp=read(dataset/'split.json');m=read(B/tag/'manifest.json')
        for name in ('producer_verification.json','versus_registered_primary.json','scorecard.json'):
            store(root+name,d/name)
        store(root+'lock.json',d/'lock.json',s['scorecard_parent_lock_sha256']);store(root+'case_ranks.csv',d/'case_ranks.csv',s['case_ranks_sha256'])
        store(root+'main_lock.json',p/'lock.json',primary['prediction_lock_sha256']);store(root+'main_scorecard.json',p/'scorecard.json')
        store(root+'main_case_ranks.csv',p/'case_ranks.csv',primary['case_ranks_sha256'])
        store(root+'producer_commitment.json',B/tag/'orders/commitment.json',l['files'][str((B/tag/'orders/commitment.json').relative_to(BASE))]);store(root+'feature_manifest.json',B/tag/'manifest.json')
        store(root+'masked.parquet',dataset/'masked.parquet',sp['masked_sha256']);store(root+'split.json',dataset/'split.json',l['files'][str((dataset/'split.json').relative_to(BASE))]);store(root+'selected_answers.json',dataset/sp['private_answers'],l['truth_sha256_from_split']);store(root+'selected_provenance.json',dataset/sp['private_provenance'],sp['provenance_sha256'])
        store(root+'r167.csv',base,l['files'][l['baseline']]);store(root+'secondary.csv',BASE/l['selected'],l['files'][l['selected']]);arm=primary['primary'];store(root+'r168.csv',BASE/pl['arms'][arm],pl['files'][pl['arms'][arm]])
        if tag in ('AS','AT'):
            f=HERE/('fresh' if tag=='AS' else 'supplement')/'baseline_lock.json';store(root+'baseline_lock.json',f,l['files'][str(f.relative_to(BASE))])
        for c in l['ids']:
            f=B/tag/(c+'.npz');require(m['queries'][c]['sha256']==l['files'][str(f.relative_to(BASE))],tag+' slate prelock differs');store(root+'features/'+c+'.npz',f,m['queries'][c]['sha256'])
    manifest={k:digest(v) for k,v in items.items()};output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=output.parent,delete=False,suffix='.zip') as tmp:tmp_path=Path(tmp.name)
    try:
        with zipfile.ZipFile(tmp_path,'w') as z:
            for name,b in sorted({**items,'manifest.json':encode(manifest)}.items()):
                zi=zipfile.ZipInfo(name,(2026,12,2,0,0,0));zi.compress_type=zipfile.ZIP_STORED if name.endswith('.npz') else zipfile.ZIP_DEFLATED
                z.writestr(zi,b)
        receipt=verify(tmp_path,tags)
        require(not output.exists() or sha(output)==receipt['archive_sha256'],'Would replace a different archive')
        os.replace(tmp_path,output);return receipt
    finally:tmp_path.unlink(missing_ok=True)


def reconstruct(z,water,coefs):
    import numpy as np
    rank=z['rank'].copy();rank[rank==0]=1001
    forward=np.log(1002/(1+np.minimum(rank[:,0],rank[:,2])));measured=np.log(1002/(1+rank[:,4]))
    outside=z['head_rank']==0;prior=-np.log(np.maximum(1,z['head_rank']))
    prior[outside]=-np.log(26.)-.45*np.log(np.maximum(1,rank[outside].min(1)))
    x=z['x'];physical=np.stack([np.clip((x[:,j]-np.median(x[:,j]))/max(float(np.std(x[:,j])),.04),-5,5) for j in range(5)],axis=1)
    matrix=np.column_stack([forward,measured,np.minimum(forward,measured),physical,outside,physical[:,1]*water]);values=prior+matrix@np.asarray(coefs)
    return np.argsort(-values,kind='stable')[:25]


def candidate_composition(smiles, fallback):
    # Explicit atom counts provide a fast first screen. Ambiguous tokens use the organizer parser.
    count=Counter()
    for symbol in ATOM_TOKENS.findall(smiles):
        if symbol.startswith('['):
            atom=BRACKET_ATOM.match(symbol)
            if atom is None:return fallback(smiles)
            symbol=atom[1]
        elif symbol not in ORGANIC:
            return fallback(smiles)
        if symbol!='H':count[symbol.capitalize()]+=1
    return tuple(sorted(count.items()))


def verify(archive,tags=TAGS):
    import numpy as np
    import pandas as pd
    import pyarrow.parquet as pq
    from rdkit import RDLogger
    RDLogger.DisableLog('rdApp.*')
    with zipfile.ZipFile(archive) as z:
        names=z.namelist();j=lambda n:json.loads(z.read(n));members=j('manifest.json')
        require(len(names)==len(set(names)) and set(names)==set(members)|{'manifest.json'},'Unexpected archive membership')
        for n,h in members.items():require(digest(z.read(n))==h,'Checksum differs '+n)
        require(members['methods/organizer_metric.py']==METRIC,'Unexpected metric')
        metric=types.ModuleType('organizer_metric');metric.__file__='methods/organizer_metric.py';exec(compile(z.read(metric.__file__),metric.__file__,'exec'),metric.__dict__);metric.install_dependencies()
        key=lru_cache(120000)(metric.canonicalize_smiles_to_ik14);comp=lru_cache(140000)(metric.heavy_atom_composition);metric.canonicalize_smiles_to_ik14=key;metric.heavy_atom_composition=comp
        reg=j('methods/secondary_registration.json');prime=j('methods/primary_registration.json');policy=j('fitted/policy.json');pre=j('fitted/secondary_prelock.json');fit=j('selection/secondary_fit_overlap.json')
        require(reg['policy_sha256']==members['fitted/policy.json'] and reg['independent_development_freeze_sha256']==members['fitted/secondary_prelock.json'] and reg['main_registration_sha256']==members['methods/primary_registration.json'],'Policy registration differs')
        require(not reg['qualifies_for_submission'] and policy['chosen']==reg['arm']=='physical_and_sources/full','Different registered arm')
        for f in ('policy.json','rank.py','extract.py','features.py','protocol.json','ranking_protocol.json','bridge.cpp','bridge.so'):
            require(pre['files']['spectre168/pools/broad/'+f]==members['fitted/'+f],'Fitted implementation differs '+f)
        require(fit['primary_receipt_sha256']==members['selection/fit_overlap_after.json'] and fit['secondary_registration_sha256']==members['methods/secondary_registration.json'],'Secondary fit audit differs')
        results={}
        for tag in tags:
            p=tag+'/';read=lambda f:j(p+f);lock=read('lock.json');s=read('scorecard.json');pl=read('main_lock.json');ps=read('main_scorecard.json');sp=read('split.json');v=read('producer_verification.json');man=read('feature_manifest.json');report=read('producer_commitment.json');pair=read('versus_registered_primary.json');answers=read('selected_answers.json')
            require(s['eligible_for_submission'] is False and s['method']==reg['method'] and ps['method']==prime['method'],'Incorrect methods')
            require(members[p+'lock.json']==s['scorecard_parent_lock_sha256'] and members[p+'main_lock.json']==ps['prediction_lock_sha256']==v['central_primary_prediction_lock_sha256'],'Prediction lock differs')
            require(members[p+'case_ranks.csv']==s['case_ranks_sha256'] and members[p+'main_case_ranks.csv']==ps['case_ranks_sha256'],'Rank file differs')
            require(members[p+'selected_answers.json']==s['truth_sha256']==ps['outcome_sha256']==lock['truth_sha256_from_split']==sp['answers_sha256'],'Truth differs')
            require(members[p+'masked.parquet']==sp['masked_sha256']==man['mask_sha256'] and members[p+'selected_provenance.json']==sp['provenance_sha256'],'Source hash differs')
            require(members[p+'feature_manifest.json']==report['feature_sha256']==v['feature_manifest_sha256'] and members[p+'producer_commitment.json']==v['producer_commitment_sha256'],'Feature source differs')
            require(members[p+'secondary.csv']==report['files']['selected.csv']==report['files'][reg['arm'].replace('/','_')+'.csv']==v['selected_order_sha256']==lock['files'][lock['selected']],'Secondary order differs')
            require(members[p+'r167.csv']==lock['files'][lock['baseline']] and members[p+'r168.csv']==pl['files'][pl['arms'][ps['primary']]],'Other order differs')
            require(pair['primary_scorecard_sha256']==members[p+'main_scorecard.json'] and pair['secondary_scorecard_sha256']==members[p+'scorecard.json'],'Paired comparison differs')
            if tag in ('AS','AT'):require(members[p+'baseline_lock.json']==lock['files']['spectre168/eval/'+('fresh' if tag=='AS' else 'supplement')+'/baseline_lock.json'],'Baseline anchor differs')
            ids=sorted(answers);require(ids==sorted(lock['ids'])==sorted(pl['case_ids'])==sorted(man['queries']),'Different scored roster')
            scan_groups={c:set() for c in ids}
            for row in pq.read_table(io.BytesIO(z.read(p+'masked.parquet')),columns=['molecule_id','adduct']).to_pylist():scan_groups[row['molecule_id']].add(row['adduct'])
            tables={a:pd.read_csv(io.BytesIO(z.read(p+a+'.csv')),keep_default_na=False) for a in ('r167','r168','secondary')}
            for t in tables.values():require(t.columns.tolist()==['molecule_id','smiles'] and sorted(t['molecule_id'])==ids,'Invalid prediction roster')
            strings={a:dict(t.itertuples(index=False,name=None)) for a,t in tables.items()}
            rank_file=lambda name:{r['molecule_id']:r for r in csv.DictReader(io.StringIO(z.read(p+name).decode()))}
            ranks=rank_file('case_ranks.csv');mainr=rank_file('main_case_ranks.csv');require(sorted(ranks)==sorted(mainr)==ids,'Bad scorecard cases')
            solved={};extra={};formula_targets=0
            for c in ids:
                truth={(key(a),comp(a)) for a in answers[c]['smiles']};comps={x[1] for x in truth};require({x[0] for x in truth}=={answers[c]['key']},'Unexpected gold normalization')
                def target(sm):return comp(sm) in comps and (key(sm),comp(sm)) in truth
                water=bool(scan_groups[c]&WATER);require(ranks[c]['group']==mainr[c]['group']==('water_loss' if water else 'other'),'Adduct group differs')
                row={a:strings[a][c].split(';') for a in tables};solved[c]={}
                for a,pred in row.items():
                    require(len(pred)==25 and len({key(sm) for sm in pred})==25 and all(key(sm) for sm in pred),'Invalid top 25')
                    n=next((j for j,sm in enumerate(pred,1) if target(sm)),0);published=mainr[c][ps['primary']] if a=='r168' else ranks[c][a]
                    require(n==int(published or 0),'Rank replay differs');solved[c][a]=n
                name=p+'features/'+c+'.npz';require(members[name]==man['queries'][c]['sha256']==lock['files']['spectre168/pools/broad/'+tag+'/'+c+'.npz'],'Original feature bytes differ')
                with np.load(io.BytesIO(z.read(name)),allow_pickle=False) as raw:
                    smiles=raw['sm'].tolist();correct=[i for i,sm in enumerate(smiles) if candidate_composition(sm,comp) in comps and target(sm)];arch_keys=raw['key'];aug=raw['augmented'];new=reconstruct(raw,water,policy['coefficients']['physical_and_sources']['coef'])
                    require(correct==list(np.flatnonzero(arch_keys==answers[c]['key'])),'Candidate structures and stored identities disagree')
                    require([smiles[i] for i in new]==row['secondary'],'Fitted model fails to reproduce the ordered top 25')
                    small=any(bool(aug[i]) for i in correct);broad=bool(correct);formula_targets+=len(correct)
                    require(int(small)==int(ranks[c]['in_280']) and int(broad)==int(ranks[c]['in_broad']) and len(smiles)==int(ranks[c]['broad_candidate_count']),'Stage reachability differs')
                    extra[c]=(small,broad)
            for group,gs in s['statistics'].items():
                sub=[c for c in ids if group=='all' or ranks[c]['group']==group];solution=pd.DataFrame([(c,','.join(answers[c]['smiles'])) for c in sub],columns=['molecule_id','smiles'])
                per={}
                for a in tables:
                    frame=tables[a][tables[a]['molecule_id'].isin(sub)].copy();val=metric.score(solution,frame,'molecule_id',max_rank=25)
                    per[a]=[Fraction(1,n) if n else Fraction(0) for c in sub for n in [solved[c][a]]]
                    wanted=gs['official_mrr25'] if a=='secondary' else (gs['baseline'] if a=='r167' else ps['statistics'][group][ps['primary']]['official_mrr25'])
                    require(same(val,wanted) and same(val,float(sum(per[a])/len(sub))),'Organizer MRR differs')
                for old,stats,field in [('r167',gs,'delta'),('r168',pair['groups'][group],'secondary_minus_primary')]:
                    delta=[b-a for a,b in zip(per[old],per['secondary'])];rng=np.random.default_rng(1671202)
                    ci=np.quantile(np.array(delta,dtype=float)[rng.integers(len(sub),size=(40000,len(sub)))].mean(1),[.025,.975])
                    require(same(stats[field],float(sum(delta)/len(sub))) and np.allclose(ci,stats['paired_bootstrap_95'],rtol=0,atol=1e-12),'Paired effect differs')
                require(gs['primary_top1']==per['secondary'].count(1) and gs['primary_top25']==sum(bool(v) for v in per['secondary']) and gs['augmented_reachable']==sum(extra[c][0] for c in sub) and gs['broad_reachable']==sum(extra[c][1] for c in sub),'Stage or ranking count differs')
            all_stats=s['statistics']['all'];results[tag]=dict(n=len(ids),secondary_organizer_mrr25=all_stats['official_mrr25'],r167_organizer_mrr25=all_stats['baseline'],registered_primary_mrr25=ps['statistics']['all'][ps['primary']]['official_mrr25'],augmented_reachable=all_stats['augmented_reachable'],broad_reachable=all_stats['broad_reachable'],top1=all_stats['primary_top1'],top25=all_stats['primary_top25'],exact_feature_reranked_cases=len(ids))
    with archive.open('rb') as handle:archive_hash=hashlib.file_digest(handle,'sha256').hexdigest()
    return dict(archive_sha256=archive_hash,bytes=archive.stat().st_size,verified_members=len(members),verified_panels=results,secondary_has_submission_authority=False)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__);cli.add_argument('command',choices=['build','verify']);cli.add_argument('archive',type=Path);cli.add_argument('--receipt',type=Path)
    a=cli.parse_args();result=build(a.archive) if a.command=='build' else verify(a.archive)
    if a.receipt:a.receipt.write_bytes(encode(result))
    print(json.dumps(result,indent=2),flush=True)
