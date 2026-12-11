"""Bind the final fit inventory and source-copy checks to the registered R168 policy."""
import gzip
import hashlib
import json

from rdkit import RDLogger
from common162 import read,save,sha
from fit_exposure import BASE,P,inputs,match_inputs


def main():
    RDLogger.DisableLog('rdApp.*')
    audit=read(P/'strict/r168_fit_after.json')
    early=read(P/'strict/r168_fit_after_inputs.json')
    verification=read(P/'selection_verification.json')
    lock=P.parent/'primary_registration.json'
    assert verification['primary_registration_sha256']==sha(lock)
    registration=read(lock)
    assert all(sha(BASE/path)==expected for path,expected in registration['policy_sha256'].items())
    reg=inputs();latest={name:sha(path) for name,path in reg.items()}
    delta={name:path for name,path in reg.items() if early.get(name)!=latest[name]}
    flagged=set(audit['excluded'])
    if delta:
        staged=json.load(gzip.open(P/'strict/staged.json.gz'))
        extra=match_inputs(delta,staged)
        flagged.update(extra['excluded'])
    for folder in ('full_panel','original_full_panel'):
        gold=read(P/folder/'private/answers.json')
        audit[folder+'_overlaps']=sum(bool({r['key'],*r['raw_keys']}&flagged) for r in gold.values())
        audit[folder+'_possible_same_acquisition_cases']=verification['panels'][folder]['possible_same_July_acquisition_cases']
    scoped=read(BASE/'spectre168/wide/reference.json');aud=dict(audit);aud.pop('excluded')
    aud.update(final_registered_method=registration['method'],final_registration_sha256=sha(lock),
        fitted_wide_reference_structures=scoped['molecules'],fitted_wide_reference_scans=scoped['scans'],
        final_input_file_count=len(reg),later_changed_or_added_development_inputs=len(delta),
        final_input_inventory_sha256=hashlib.sha256(json.dumps(latest,sort_keys=True).encode()).hexdigest(),
        independent_chemical_and_acquisition_verification_sha256=sha(P/'selection_verification.json'),
        historical_unknown='Fitting identities of coefficient-only legacy models have incomplete manifests.',
        validation_scores_opened_for_this_check=False)
    save(P/'strict/r168_fit_close_inputs.json',latest)
    save(P/'fit_overlap_after.json',aud)
    print('Closed ranker exposure audit:',len(reg),'inputs;',len(delta),'late files;',aud['full_panel_overlaps'],aud['original_full_panel_overlaps'],'overlapping structure(s).',flush=True)

if __name__=='__main__':main()
