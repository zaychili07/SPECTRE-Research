"""Build and independently verify a portable result archive using only scored material."""
import argparse
import csv
from fractions import Fraction
from functools import lru_cache
import gzip
import hashlib
import io
import json
import math
import os
from pathlib import Path
import tempfile
import types
import zipfile

import pandas as pd

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[1]
METRIC_HASH = 'c61d163f1bb768313fd0863822952f035f343924f37e3f5e4b5883ccef7e6201'
METRIC_MEMBER = 'methods/organizer_metric.py'
MANIFEST = 'manifest.json'


def checksum(data):
    return hashlib.sha256(data).hexdigest()


def encode(obj):
    return (json.dumps(obj, ensure_ascii=True, sort_keys=True, separators=(',', ':')) + '\n').encode()


def read_json(path):
    return json.loads(path.read_bytes())


def require(ok, message):
    if not ok:
        raise ValueError(message)


def compact_stage(path, ids):
    import numpy as np
    if path.is_dir():
        stage = {}
        for case in ids:
            with np.load(path / (case + '.npz')) as data:
                stage[case] = data['sm'].tolist()
    elif path.suffix == '.gz':
        with gzip.open(path) as stream:
            stage = json.load(stream)
    else:
        stage = read_json(path)
    require(set(stage) == set(ids), 'Stage roster differs from prediction roster')
    return gzip.compress(encode(stage), compresslevel=4, mtime=0)


def build(output, result_root):
    from judge import panel
    items = {}
    def include(member, path, expectation=None):
        data = path.read_bytes()
        require(expectation is None or checksum(data) == expectation, 'Changed input ' + str(path))
        items[member] = data
    include(METRIC_MEMBER, BASE/'spectre148/prior147/reference/official_metric.py', METRIC_HASH)
    for name in ('judge.py','confirm_panel.py','coverage_after.py','baseline.py','fingerprint_cache.py','register.py','freeze.py','archive.py','stage_report.py','stage_union.py','secondary.py','README.md','parent_archive_verification.json','R167_frozen_limits.json','primary_registration.json','secondary_registration.json'):
        include('methods/'+name, HERE/name)
    for name in ('source_receipt.json','protocol.json','README.md','public_reserve.json','assemble_audit.py','prepare.py','precursors.py','fit_exposure.py','finalize.py'):
        include('selection/'+name, HERE/'availability'/name)
    for optional in ('close_exposure.py','fit_overlap_after.json','secondary_fit_check.py','secondary_fit_overlap.json','selection_verification.json','verify_selection.py','source_mix.py','source_mix.json'):
        path=HERE/'availability'/optional
        if path.is_file():
            include('selection/'+optional,path)
    inc=read_json(HERE/'primary_registration.json')
    for name,digest in inc['policy_sha256'].items():
        source=BASE/name
        if source.stat().st_size < 16_000_000:
            include('policy/'+name,source,digest)
    for tag in ('AR','AS','AT'):
        root=result_root/tag
        lock=read_json(root/'lock.json')
        grade=read_json(root/'scorecard.json')
        require(grade['panel']==tag and grade['method']==inc['method'] and grade['primary']==inc['arm'],tag+' wrong primary or panel')
        dataset,_,_=panel(tag)
        spec=read_json(dataset/'split.json')
        prefix=tag+'/'
        include(prefix+'lock.json', root/'lock.json', grade['prediction_lock_sha256'])
        include(prefix+'scorecard.json',root/'scorecard.json')
        include(prefix+'stage_provenance.json',root/'stage_provenance.json')
        if (root/'mathematical_limits.json').is_file():
            include(prefix+'mathematical_limits.json',root/'mathematical_limits.json')
        include(prefix+'case_ranks.csv',root/'case_ranks.csv',grade['case_ranks_sha256'])
        include(prefix+'masked.parquet',dataset/'masked.parquet',spec['masked_sha256'])
        include(prefix+'split.json',dataset/'split.json',lock['files'][str((dataset/'split.json').relative_to(BASE))])
        include(prefix+'selected_answers.json',dataset/spec['private_answers'],lock['truth_sha256_from_split'])
        include(prefix+'selected_provenance.json',dataset/spec['private_provenance'],spec['provenance_sha256'])
        if (dataset/'sources.json').is_file():
            include(prefix+'sources.json',dataset/'sources.json')
        for arm,path in lock['arms'].items():
            include(prefix+'predictions/'+arm+'.csv',BASE/path,lock['files'][path])
        for name,path in lock['stages'].items():
            items[prefix+'stages/'+name+'.json.gz']=compact_stage(BASE/path,lock['case_ids'])
        u=HERE/'union'/tag
        ul=read_json(u/'lock.json')
        include(prefix+'union_lock.json',u/'lock.json',read_json(root/'stage_provenance.json')['union_lock_sha256'])
        include(prefix+'physical_union.json.gz',u/'candidates.json.gz',ul['candidates_sha256'])
        measured=HERE.parent/'wide'/tag/'admission.csv'
        include(prefix+'measured_admission.csv',measured,ul['inputs'][str(measured.relative_to(BASE))])
        if tag=='AR':
            study=BASE/'spectre167/confirmation'
        else:
            study=HERE/('fresh' if tag=='AS' else 'supplement')
            include(prefix+'baseline_lock.json',study/'baseline_lock.json',lock['files'][str((study/'baseline_lock.json').relative_to(BASE))])
            include(prefix+'broad_blocks_commitment.json',study/'broad_blocks_commitment.json')
        include(prefix+'broad_coverage.json',study/'broad_coverage.json')
    manifest={k:checksum(v) for k,v in sorted(items.items())}
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=output.parent,delete=False,suffix='.zip') as handle:
        tmp=Path(handle.name)
    try:
        with zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
            for member,data in sorted({**items,MANIFEST:encode(manifest)}.items()):
                zi=zipfile.ZipInfo(member,(2026,12,2,0,0,0))
                zi.compress_type=zipfile.ZIP_DEFLATED
                z.writestr(zi,data)
        receipt=verify(tmp)
        if output.exists():
            require(checksum(output.read_bytes())==receipt['archive_sha256'],'Would replace a different verified archive')
        os.replace(tmp,output)
        print(json.dumps(receipt,indent=2),flush=True)
    finally:
        tmp.unlink(missing_ok=True)


def verify(archive):
    import numpy as np
    from rdkit import RDLogger
    RDLogger.DisableLog('rdApp.*')
    with zipfile.ZipFile(archive) as z:
        names=z.namelist()
        manifest=json.loads(z.read(MANIFEST))
        require(len(names)==len(set(names)) and set(names)==set(manifest)|{MANIFEST},'Unexpected archive membership')
        for name,h in manifest.items():
            require(checksum(z.read(name))==h,'Archive checksum mismatch: '+name)
        metric_source=z.read(METRIC_MEMBER)
        require(checksum(metric_source)==METRIC_HASH,'Organizer implementation differs')
        metric=types.ModuleType('organizer_metric')
        metric.__file__=METRIC_MEMBER
        exec(compile(metric_source,METRIC_MEMBER,'exec'),metric.__dict__)
        metric.install_dependencies()
        key=lru_cache(None)(metric.canonicalize_smiles_to_ik14)
        atoms=lru_cache(None)(metric.heavy_atom_composition)
        metric.canonicalize_smiles_to_ik14=key
        metric.heavy_atom_composition=atoms
        read=lambda name:json.loads(z.read(name))
        verified={}
        registration=read('methods/primary_registration.json')
        for tag in ('AR','AS','AT'):
            path=tag+'/'
            score=read(path+'scorecard.json')
            lock=read(path+'lock.json')
            sp=read(path+'split.json')
            require(manifest[path+'lock.json']==score['prediction_lock_sha256'],'Lock mismatch')
            require(manifest[path+'case_ranks.csv']==score['case_ranks_sha256'],'Case rank mismatch')
            require(manifest[path+'selected_answers.json']==lock['truth_sha256_from_split']==sp['answers_sha256']==score['outcome_sha256'],'Truth mismatch')
            require(manifest[path+'masked.parquet']==sp['masked_sha256'] and manifest[path+'selected_provenance.json']==sp['provenance_sha256'],'Source mismatch')
            require(score['primary']==registration['arm'] and score['method']==registration['method'],'Wrong registered primary')
            if tag=='AS':
                require(lock['primary_registration_sha256']==manifest['methods/primary_registration.json'],'Registration mismatch')
            gold=read(path+'selected_answers.json')
            ids=sorted(gold)
            require(ids==sorted(lock['case_ids']) and len(ids)==score['n'],'Incorrect scored roster')
            case_rows=list(csv.DictReader(io.StringIO(z.read(path+'case_ranks.csv').decode())))
            published={r['molecule_id']:r for r in case_rows}
            require(len(case_rows)==len(ids) and set(published)==set(ids),'Rank rows differ from cohort')
            truth={c:{(key(v),atoms(v)) for v in gold[c]['smiles']} for c in ids}
            def rank(case,order):
                compositions={x[1] for x in truth[case]}
                return next((i for i,s in enumerate(order,1) if atoms(s) in compositions and (key(s),atoms(s)) in truth[case]),0)
            solution=pd.DataFrame([(c,','.join(gold[c]['smiles'])) for c in ids],columns=['molecule_id','smiles'])
            for arm,original in lock['arms'].items():
                member=path+'predictions/'+arm+'.csv'
                require(manifest[member]==lock['files'][original],'Prediction mismatch')
                predictions=pd.read_csv(io.BytesIO(z.read(member)),keep_default_na=False)
                require(list(predictions.columns)==['molecule_id','smiles'] and sorted(predictions.molecule_id)==ids,'Invalid prediction roster')
                rows={}
                for case,v in predictions.itertuples(index=False):
                    smiles=v.split(';')
                    require(len(smiles)==25 and len({(key(s),atoms(s)) for s in smiles})==25,'Invalid top-25')
                    rows[case]=rank(case,smiles)
                    require(rows[case]==int(published[case][arm] or 0),'Case rank does not reproduce')
                official=metric.score(solution,predictions,'molecule_id',max_rank=25)
                for group,score_arms in score['statistics'].items():
                    subset=[c for c in ids if group=='all' or published[c]['group']==group]
                    stats=score_arms[arm]
                    vals=[rows[c] for c in subset]
                    exact=sum((Fraction(1,r) if r else Fraction(0)) for r in vals)/len(vals)
                    require(str(exact)==stats['primary_fraction'] and sum(r==1 for r in vals)==stats['primary_top1'] and sum(bool(r) for r in vals)==stats['primary_top25'],'Cohort statistics do not reproduce')
                    old=[int(published[c]['r167'] or 0) for c in subset]
                    changes=np.array([(1/n if n else 0)-(1/b if b else 0) for b,n in zip(old,vals)])
                    rng=np.random.default_rng(1671202)
                    interval=np.quantile(changes[rng.integers(len(subset),size=(40000,len(subset)))].mean(1),[.025,.975])
                    require(np.allclose(interval,stats['paired_bootstrap_95'],rtol=0,atol=1e-12),'Paired interval does not reproduce')
                require(math.isclose(official,score['statistics']['all'][arm]['official_mrr25'],rel_tol=0,abs_tol=1e-12),'Official score differs')
            for name in lock['stages']:
                slate=json.loads(gzip.decompress(z.read(path+'stages/'+name+'.json.gz')))
                require(set(slate)==set(ids),'Stage roster differs')
                ranks={c:rank(c,slate[c]) for c in ids}
                require(all(r==int(published[c][name] or 0) for c,r in ranks.items()),'Stage attribution does not reproduce')
                for group,result in score['stage_retention'].items():
                    subset=[c for c in ids if group=='all' or published[c]['group']==group]
                    require(sum(ranks[c]>0 for c in subset)==result[name]['reachable'],'Stage retention differs')
            union=json.loads(gzip.decompress(z.read(path+'physical_union.json.gz')))
            extra=read(path+'stage_provenance.json')
            measured=pd.read_csv(io.BytesIO(z.read(path+'measured_admission.csv')),keep_default_na=False).set_index('molecule_id')
            for c in ids:
                u=rank(c,union[c])
                m=rank(c,measured.loc[c,'smiles'].split(';'))
                require(u==extra['cases'][c]['all_scored_candidates'] and m==extra['cases'][c]['measured_head'],'Union does not reproduce')
            val=score['statistics']['all'][score['primary']]['official_mrr25']
            require(score['passes_submission_gate']==((val>=registration['threshold']) if tag=='AS' else None),'Gate incorrectly applied')
            verified[tag]={'molecules':len(ids),'primary':score['primary'],'official_mrr25':val,'passes_submission_gate':score['passes_submission_gate']}
    return {'archive_sha256':checksum(archive.read_bytes()),'bytes':archive.stat().st_size,'verified_files':len(manifest),'verified_panels':verified}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    commands=p.add_subparsers(dest='operation',required=True)
    b=commands.add_parser('build')
    b.add_argument('archive',type=Path)
    b.add_argument('--results',type=Path,default=HERE/'results')
    v=commands.add_parser('verify')
    v.add_argument('archive',type=Path)
    a=p.parse_args()
    if a.operation=='build':
        build(a.archive,a.results)
    else:
        print(json.dumps(verify(a.archive),indent=2))
