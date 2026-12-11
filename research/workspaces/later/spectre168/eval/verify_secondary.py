"""Check secondary code, fitted policy, slate memberships and named output before independent grading."""
import argparse
from pathlib import Path
from common162 import read,sha
from judge import HERE,BASE,panel,cases,commit,validate_file

BROAD=HERE.parent/'pools/broad'

def verify(tag, require_primary=True):
    reg=read(HERE/'secondary_registration.json');policy=read(BROAD/'policy.json');pre=read(BROAD/'secondary_prelock.json')
    validate_file(BROAD/'policy.json',reg['policy_sha256']);validate_file(BROAD/'secondary_prelock.json',reg['independent_development_freeze_sha256'])
    validate_file(HERE/'primary_registration.json',reg['main_registration_sha256'])
    if reg['qualifies_for_submission'] or policy['chosen']!=reg['arm'] or tag not in pre['eligible_panels']:raise ValueError('Different registration or policy')
    for name,h in pre['files'].items():validate_file(BASE/name,h)
    in_dir=BROAD/tag;out=in_dir/'orders';manifest=read(in_dir/'manifest.json');reference=read(out/'commitment.json')
    if reference['chosen']!=reg['arm'] or reference['panel']!=tag or manifest['panel']!=tag:raise ValueError('Different output method or tag')
    validate_file(in_dir/'manifest.json',reference['feature_sha256']);validate_file(BROAD/'policy.json',reference['policy_sha256'])
    for name,h in reference['files'].items():validate_file(out/name,h)
    validate_file(out/'selected.csv',sha(out/(reg['arm'].replace('/','_')+'.csv')))
    validate_file(out/'wide_proposals.json.gz',reference['proposals_sha256'])
    for name,h in manifest['code'].items():validate_file(BROAD/name,h)
    root,_,_=panel(tag);mask=root/'masked.parquet'
    validate_file(mask,manifest['mask_sha256']);ids=set(cases(mask))
    if set(manifest['queries'])!=ids or set(manifest['sources'])!=ids:raise ValueError('Mask and query roster differ')
    for case,row in manifest['queries'].items():
        if not row['queries_with_five_lanes']:raise ValueError('Incomplete route data')
        validate_file(in_dir/(case+'.npz'),row['sha256'])
    primary=HERE/'results'/tag/'lock.json'
    if require_primary and not primary.is_file():raise ValueError('Central primary has yet to be sealed')
    if primary.is_file():
        primary_lock=read(primary)
        if primary_lock['panel']!=tag or set(primary_lock['case_ids'])!=ids:raise ValueError('Different primary roster')
    obj=dict(panel=tag,selected_primary_or_secondary='secondary',method=reg['method'],selected_arm=reg['arm'],registered_as_nonqualifying=True,
             assessed_queries=len(ids),fit_policy_sha256=sha(BROAD/'policy.json'),original_development_freeze_sha256=sha(BROAD/'secondary_prelock.json'),
             secondary_registration_sha256=sha(HERE/'secondary_registration.json'),selected_order_sha256=sha(out/'selected.csv'),
             producer_commitment_sha256=sha(out/'commitment.json'),feature_manifest_sha256=sha(in_dir/'manifest.json'),
             central_primary_prediction_lock_sha256=sha(primary) if primary.exists() else None,
             central_secondary_judge_sha256=sha(HERE/'secondary.py'),verifier_sha256=sha(Path(__file__)))
    dest=HERE/'secondary'/tag/'producer_verification.json';commit(dest,obj,True);print(tag,'producer verified',len(ids),sha(dest),flush=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('tag',choices=['AR','AS','AT']);args=parser.parse_args();verify(args.tag)
