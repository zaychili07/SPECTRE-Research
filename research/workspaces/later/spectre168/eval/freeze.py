"""Reconcile the immutable R167 score and the scope of its mathematical bounds."""
from fractions import Fraction
from pathlib import Path
from statistics import mean
import csv
import hashlib
import json
import sys

BASE = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
C = BASE / "spectre167/confirmation"
R = BASE / "spectre167"
A = BASE / "spectre166"
TRUSTED = {
    C / "scorecard.json": "db23ec1184fe6cfa096f2080350815f631cee7cec5acb5b0fe2ac151ac55d53b",
    C / "prediction_lock.json": "88023f3977643b367ff771b91d8123f16fc264ce83a874db8ca3bd414d2632b2",
    C / "policy.json": "dbc15f4017aa568ee88ca510984d37fd281fd92c28b5c518afe388a604d9a596",
    C / "broad_coverage.json": "7ad07509dfa0489e562abecb3bc7b6ae2c9107b77ad95cd33e56f23816e641fa",
    C / "deliver/SPECTRE_R167_fresh_confirmation.zip": "ad319e805e912740adcfd5b71a2573fd1f0f00b6360c8562168d3a8c2ff8aa11",
}

def load(p):
    return json.loads(p.read_text())

def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def main():
    hashes = {}
    def record(p, expected=None):
        name = str(p.relative_to(BASE))
        if name not in hashes:
            hashes[name] = sha(p)
        if expected is not None and hashes[name] != expected:
            raise ValueError(f'Parent commitment changed: {name}')
    for p, wanted in TRUSTED.items():
        record(p, wanted)
    limits = load(C/'broad_coverage.json')
    score = load(C/'scorecard.json')
    lock = load(C/'prediction_lock.json')
    working = load(C/'SPECTRE_R167_working_policy.json')
    for d in [limits['artifact_sha256'], limits['catalog_files_verified_sha256'], score['files_sha256'],
              lock['files'], lock['worker_code_sha256'], working['verified_files_sha256'],
              load(C/'policy.json')['files_sha256'], load(R/'adduct/lock.json')['files']]:
        for name, want in d.items():
            record(BASE/name, want)
    for c, want in load(C/'broad_blocks_commitment.json')['query_blocks'].items():
        record(C/'work/blocks'/(c+'.zst'), want)
    for p in [C/'SPECTRE_R167_working_policy.json',C/'postgrade_availability.json',C/'paired_uncertainty.json',
              R/'deep/summary.json',R/'deep/protocol.json',R/'deep/external_full/scorecard.json',R/'deep/internal/scorecard.json',
              R/'projection/scorecard.json',R/'duel/rescue/scorecard.json',R/'duel/unrestricted/scorecard.json',
              R/'rescue/scorecard.json',R/'unrestricted/scorecard.json',R/'adduct/postgrade_scorecard.json',R/'adduct/broad_scorecard.json',
              R/'deep/external_full/case_ranks.csv',R/'deep/internal/case_ranks.csv',R/'projection/case_ranks.csv']:
        record(p)
    for path in (A/'panel',A/'external/full_panel',R/'next_holdout/full_panel'):
        spec=load(path/'split.json');record(path/'split.json')
        record(path/'masked.parquet',spec['masked_sha256'])
        record(path/spec.get('private_answers','answers.json'),spec['answers_sha256'])
    with (C/'case_ranks.csv').open() as f:
        rows=list(csv.DictReader(f))
    ranks=[int(row['r167_rank'] or 0) for row in rows]
    h=sum(bool(v) for v in ranks)
    rr=sum((Fraction(1,v) for v in ranks if v),Fraction())
    n=len(rows)
    assert str(rr/n)==score['statistics']['primary_fraction']
    assert n==48 and h==22 and h/n==load(C/'postgrade_availability.json')['groups']['all']['perfect_ranking_ceiling']
    outputs=dict(method="R167 ordinary weight-1 adduct ranker; full measured data. Parent files are immutable.",
        recorded_status="Previously fresh external AR is reopened for R168 transfer. Tuning is confined to older AP/AQ or other documented train/DEV. A new blinded panel alone can clear the fresh submission gate.",
        examined_molecules=n, full_scans=score['spectra'], firsts=ranks.count(1), retained_correct=h,
        mrr25=float(rr/n), mrr25_exact=str(rr/n), retained_fraction=str(Fraction(h,n)),
        mean_reciprocal_rank_conditioned_on_hit_exact=str(rr/h), mean_reciprocal_rank_conditioned_on_hit=float(rr/h),
        fixed_membership_ceiling=float(Fraction(h,n)), fixed_correct_contribution=float(rr),
        minimum_new_firsts_with_old_ranks_held=14, minimum_new_firsts_if_all_old_hits_first=2,
        water_loss=score['subgroup_descriptive']['water_loss'], no_water_loss=score['subgroup_descriptive']['non_water_loss'],
        broader_source=limits['counts'], prior_deepening={"external_n":48,"native_misses":29,"previously_missing_recovered_out_of_29":8,
            "outsiders_entered_final_top25":0,"note":"Earlier R166 external cases, retrospective. Different cohort from fresh AR."},
        target_mrr25=1.0, fresh_submission_threshold=0.5, inherited_files_sha256=hashes)
    out=HERE/'R167_frozen_limits.json'
    payload=json.dumps(outputs,sort_keys=True,indent=2)+'\n'
    if out.exists() and out.read_text()!=payload:
        raise ValueError('A frozen baseline is immutable; compare and record an explicit superseding version.')
    if not out.exists():out.write_text(payload)
    print(len(hashes), sha(out),n,h,float(rr/n),float(rr/h))
if __name__=='__main__':main()
