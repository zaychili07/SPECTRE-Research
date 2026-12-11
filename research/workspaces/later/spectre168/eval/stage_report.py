"""Attach committed score-slate union membership and native-source witnesses to graded case ranks."""
import argparse
import csv
import gzip
import json
from pathlib import Path
from collections import Counter

from common162 import identity,read,read_orders,save,sha
from judge import first,panel

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
BASE=ROOT.parent

def analyze(tag,result,uniondir):
    score=read(result/'scorecard.json')
    lock=read(result/'lock.json')
    assert sha(result/'lock.json')==score['prediction_lock_sha256']
    assert sha(result/'case_ranks.csv')==score['case_ranks_sha256'] and score['panel']==tag
    dataset,_,_=panel(tag)
    truthfile=dataset/'private/answers.json'
    assert sha(truthfile)==score['outcome_sha256']==lock['truth_sha256_from_split']
    gold=read(truthfile)
    unionfile=uniondir/'candidates.json.gz'
    unionlock=read(uniondir/'lock.json')
    assert sha(unionfile)==unionlock['candidates_sha256']
    for name,h in unionlock['inputs'].items():
        assert sha(BASE/name)==h
    with gzip.open(unionfile) as f:slates=json.load(f)
    head=read_orders(ROOT/'wide'/tag/'admission.csv')
    front=read((BASE/'spectre167/confirmation' if tag=='AR' else HERE/('fresh' if tag=='AS' else 'supplement'))/'broad_coverage.json')
    with (result/'case_ranks.csv').open() as f:rows=list(csv.DictReader(f))
    cohorts={}
    for row in rows:
        q=row['molecule_id']
        targets={identity(s) for s in gold[q]['smiles']}
        # Only appended candidates need new chemistry. Graded augmented membership is independently archived.
        core_n,union_n=unionlock['counts'][q]
        if len(slates[q])!=union_n:raise ValueError('Mismatched score slate')
        a=int(row['augmented'] or 0)
        appended=slates[q][core_n:]
        b=first(appended,targets)
        r=a or (core_n+b if b else 0)
        measured=first(head[q],targets)
        if bool(a or measured)!=bool(r):
            raise ValueError('Union reachability differed under full organizer chemical identity')
        status=front['cases'][q]
        before=int(row['r167'] or 0);after=int(row[score['primary']] or 0)
        category=('both_first' if before==after==1 else 'both_lower_or_miss' if before==after else
                  'new_hit' if not before else 'hit_lost' if not after else 'moved_up' if after<before else 'moved_down')
        vals=dict(augmented=a,measured_head=measured,all_scored_candidates=r,old=before,new=after,
                  category=category,native_front=status['native_rank'],upstream_pubchem_verified=status['witness'] is not None,
                  upstream_pubchem_rank=status['witness']['pubchem_lane_rank'] if status['witness'] else None)
        cohorts[q]=vals
    def summary(keys):
        ss=[cohorts[k] for k in keys]
        n=len(ss)
        up=sum(bool(x['all_scored_candidates']) for x in ss)
        hit=sum(bool(x['new']) for x in ss)
        if hit>up:raise ValueError('Ranked correct candidates missing from supplied union')
        return dict(n=n,union_reachable=up,union_ceiling=up/n,final_hits=hit,lost_between_union_and_top25=up-hit,
               missing_from_union=n-up,missing_from_union_with_verified_upstream_witness=sum(not x['all_scored_candidates'] and x['upstream_pubchem_verified'] for x in ss),
               missing_from_union_with_native_front_witness=sum(not x['all_scored_candidates'] and x['native_front'] is not None for x in ss),
               measured_adds_correct_above_augmented=sum(not x['augmented'] and bool(x['measured_head']) for x in ss),
               changes=dict(Counter(x['category'] for x in ss)))
    groups={'all':list(cohorts)}
    for row in rows:groups.setdefault(row['group'],[]).append(row['molecule_id'])
    stage_sizes=Counter(tuple(v) for v in unionlock['counts'].values())
    report=dict(panel=tag,score_sha256=sha(result/'scorecard.json'),union_lock_sha256=sha(uniondir/'lock.json'),
           stage_names={'core280':'Masked core precursor slate, nominal cap 224 despite the legacy column label.' if tag=='AR' else 'See stage capacity manifest.',
                        'augmented':'Up to 280 unique candidates following measured augmentation.',
                        'measured280':'Measured feature rescore of the same augmented candidate membership.',
                        'all_scored_candidates':'Union of augmented candidate structures and measured top-25 head; accounts for both routed branches.'},
           source_witness_limit='A PubChem witness establishes inclusion in the original encoded mass-compatible range. Unresolved cases do not establish absence.',
           sizes={'augmented_to_union':[dict(augmented=k[0],union=k[1],cases=v) for k,v in sorted(stage_sizes.items())]},
           groups={g:summary(x) for g,x in groups.items()},cases=cohorts)
    save(result/'stage_provenance.json',report)
    print(tag,report['groups']['all'],flush=True)

if __name__=='__main__':
    from rdkit import RDLogger
    RDLogger.DisableLog('rdApp.*')
    p=argparse.ArgumentParser();p.add_argument('panel');a=p.parse_args()
    analyze(a.panel,HERE/'results'/a.panel,HERE/'union'/a.panel)
