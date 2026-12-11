"""Reapply the frozen physical-source audit only after the current scorecard is published."""
import argparse
import sys
from pathlib import Path
from rdkit import RDLogger
from common162 import read,sha
from judge import panel,validate_file

HERE=Path(__file__).resolve().parent
BASE=HERE.parents[1]
sys.path.insert(0,str(BASE/'spectre167/confirmation'))
import broad_coverage as historical

def run(tag,lock_path,score_path):
    score=read(score_path)
    validate_file(lock_path,score['prediction_lock_sha256'])
    lock=read(lock_path)
    if score['panel']!=tag or lock['panel']!=tag:
        raise ValueError('Run and source labels disagree')
    data,_,_=panel(tag)
    where=HERE/('fresh' if tag=='AS' else 'supplement')
    work=where/'work';baseline=read(where/'baseline_lock.json')
    validate_file(where/'baseline_lock.json',lock['files'][str((where/'baseline_lock.json').relative_to(BASE))])
    records=read(where/'broad_blocks_commitment.json')
    for q,h in records['query_blocks'].items():validate_file(work/'blocks'/(q+'.zst'),h)
    src=work/'index/fronts.json.gz';validate_file(src,baseline['files'][str(src.relative_to(BASE))])
    truth=data/'private/answers.json'
    validate_file(truth,score['outcome_sha256'])
    if sha(truth)!=lock['truth_sha256_from_split']:raise ValueError('Outcome source changed after preregistration')
    historical.HERE=where
    historical.PANEL=data
    historical.WORK=work
    historical.released=lambda:(lock_path,score_path,src,truth)
    historical.main()

if __name__=='__main__':
    RDLogger.DisableLog('rdApp.*')
    p=argparse.ArgumentParser();p.add_argument('panel',choices=('AS','AT'));p.add_argument('lock',type=Path);p.add_argument('scorecard',type=Path)
    a=p.parse_args();run(a.panel,a.lock.absolute(),a.scorecard.absolute())
