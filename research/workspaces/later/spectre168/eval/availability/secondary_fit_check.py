"""Verify the full supervised five-route fit separately from the immutable primary receipt."""
import gzip
import hashlib
import json
from rdkit import RDLogger
from common162 import read,save,sha
from fit_exposure import BASE,P,match_inputs


def main():
    from pathlib import Path
    RDLogger.DisableLog('rdApp.*');B=BASE/'spectre168/pools/broad';reg=read(P.parent/'secondary_registration.json');policy=read(B/'policy.json');pre=read(B/'secondary_prelock.json')
    primary_receipt=P/'fit_overlap_after.json';locked='2185ed783a4581923c6147cfd7ef84fbea4afc99693ded22c5d78a3fbf29f5c2'
    assert sha(primary_receipt)==locked and read(primary_receipt)['full_panel_overlaps']==0 and read(primary_receipt)['original_full_panel_overlaps']==0
    assert reg['policy_sha256']==sha(B/'policy.json') and reg['independent_development_freeze_sha256']==sha(B/'secondary_prelock.json')
    assert all(sha(BASE/name)==h for name,h in pre['files'].items())
    inventoried=read(P/'strict/r168_fit_close_inputs.json');extra={};files={};counts={};frozen={}
    for tag in ('AP','AQ','AR'):
        man_file=B/tag/'manifest.json';man=read(man_file);frozen[tag]=sha(man_file);assert len(man['queries'])==48
        if tag in ('AP','AQ'):assert policy['development_manifests'][tag]==sha(man_file)
        for c,row in man['queries'].items():
            path=B/tag/(c+'.npz');h=sha(path);name=str(path.relative_to(BASE));assert h==row['sha256'];files[name]=h
            if inventoried.get(name)!=h:extra[name]=path
        counts[tag]=len(man['queries'])
    staged=json.load(gzip.open(P/'strict/staged.json.gz'));detail=match_inputs(extra,staged);bad=set(detail['excluded']);overlaps={}
    for folder in ('full_panel','original_full_panel'):
        gold=read(P/folder/'private/answers.json');overlaps[folder]=sum(bool({row['key'],*row['raw_keys']}&bad) for row in gold.values())
    doc=dict(primary_receipt_sha256=locked,secondary_registration_sha256=sha(P.parent/'secondary_registration.json'),method=reg['method'],
             supervised_development_slates={'AP':counts['AP'],'AQ':counts['AQ']},transfer_check_only={'AR':counts['AR']},
             manifests=frozen,broad_files_sha256=hashlib.sha256(json.dumps(files,sort_keys=True).encode()).hexdigest(),
             unique_slates=len(files),checked_against_earlier_primary_inventory=len(files)-len(extra),additional_slates_screened=len(extra),
             full_panel_fit_or_history_overlap=overlaps['full_panel'],original_full_panel_fit_or_history_overlap=overlaps['original_full_panel'],
             producer_policy_sha256=sha(B/'policy.json'),limitations=read(primary_receipt)['historical_unknown'],outcomes_opened=False)
    dest=P/'secondary_fit_overlap.json'
    if dest.is_file():assert read(dest)==doc
    else:save(dest,doc)
    print('Secondary updated development-candidate overlap audit',len(files),len(extra),overlaps,sha(dest),flush=True)
if __name__=='__main__':main()
