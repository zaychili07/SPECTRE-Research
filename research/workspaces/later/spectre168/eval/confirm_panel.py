"""Evaluate the registered fresh primary once inference has committed each panel."""
import argparse
from functools import lru_cache
from pathlib import Path
from rdkit import RDLogger
from judge import HERE,BASE,seal,evaluate,panel,read,sha,validate_file,official_metric
from stage_union import build as union
from stage_report import analyze
from coverage_after import run as broad

METHOD='R168_CONDITIONAL_FRAGMENT_MEASURED'
STUDY=HERE.parent
def run(tag):
    result=HERE/'results'/tag;output=result/'lock.json'
    where=HERE/('fresh' if tag=='AS' else 'supplement')
    rank=STUDY/'ranker/predictions'/tag
    cohort=panel(tag)[0]
    reg=read(HERE/'primary_registration.json')
    confirm=read(HERE/'availability/selection_verification.json')
    overlap=read(HERE/'availability/fit_overlap_after.json')
    if sha(HERE/'primary_registration.json')!=confirm['primary_registration_sha256'] or sha(HERE/'primary_registration.json')!=overlap['final_registration_sha256']:
        raise ValueError('Selection proof is for a different primary policy')
    if overlap[f'{cohort.name}_overlaps'] or overlap[f'{cohort.name}_possible_same_acquisition_cases']:
        raise ValueError('Selected endpoint is exposed in a named primary source')
    validate_file(cohort/'split.json',overlap[f'{cohort.name}_split_sha256'])
    for name,digest in reg['policy_sha256'].items():validate_file(BASE/name,digest)
    refs=read(rank/'receipt.json')
    validate_file(rank/'r168.csv',refs['output']);validate_file(cohort/'masked.parquet',refs['masked'])
    validate_file(STUDY/'ranker/policy.json',refs['policy'])
    union(tag)
    deps=[HERE/'primary_registration.json',STUDY/'ranker/policy.json',rank/'receipt.json',
         HERE/'availability/selection_verification.json',HERE/'availability/fit_overlap_after.json',
         HERE/'availability/source_receipt.json',HERE/'union'/tag/'lock.json',Path(__file__)]
    stages=[('native_front',where/'work/index/fronts.json.gz'),('core224',STUDY/'pools'/tag),
            ('augmented',STUDY/'pools/augmented'/tag),('all_scored',HERE/'union'/tag/'candidates.json.gz')]
    seal(tag,METHOD,output,deps,[('r168',rank/'r168.csv')],stages,'r168')
    digest=sha(output)
    evaluate(output,digest,result)
    broad(tag,output.absolute(),(result/'scorecard.json').absolute())
    analyze(tag,result,HERE/'union'/tag)

if __name__=='__main__':
    RDLogger.DisableLog('rdApp.*')
    for fn in ('canonicalize_smiles_to_ik14','heavy_atom_composition'):
        setattr(official_metric,fn,lru_cache(150000)(getattr(official_metric,fn)))
    p=argparse.ArgumentParser();p.add_argument('panel',choices=('AS','AT'));run(p.parse_args().panel)
