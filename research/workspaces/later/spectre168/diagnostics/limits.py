"""Attribute the frozen policy's error only after independent organizer scoring."""
import argparse
import csv
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from rdkit import RDLogger
from common162 import identity, read, save, sha
from vertex import feature_paths, load_queries, log_prior, unit

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'eval'))
from judge import panel


def reciprocal(rank):
    return 1 / rank if rank else 0.


def diagnose(tag, scorecard):
    report = read(scorecard)
    if report['panel'] != tag or report['method'] != 'R168_CONDITIONAL_FRAGMENT_MEASURED':
        raise ValueError('Only registered, independently scored panels can be audited')
    ranks_file = scorecard.parent / 'case_ranks.csv'
    if sha(ranks_file) != report['case_ranks_sha256']:
        raise ValueError('Judged rank file changed')
    with ranks_file.open() as f:
        official = {row['molecule_id']:row for row in csv.DictReader(f)}
    base, _, _ = panel(tag)
    spec = read(base/'split.json')
    truth_file = base / spec.get('private_answers', 'answers.json')
    if sha(truth_file) != report['outcome_sha256']:
        raise ValueError('Judged answer file changed')
    truth = read(truth_file)
    queries = load_queries(tag, base / 'masked.parquet')
    with np.load(ROOT / 'calibration/model.npz') as calibrated:
        graph_weights = calibrated['all_examples'][:8]
    rows = {}
    pair_counts = Counter()
    for name, q in queries.items():
        target = {identity(s) for s in truth[name]['smiles']}
        pos = [i for i,s in enumerate(q.sm) if identity(str(s)) in target]
        before = int(official[name]['r167'] or 0)
        after = int(official[name]['r168'] or 0)
        row = dict(group=official[name]['group'], reachable_in_augmented_slate=bool(pos),
                   reachable_in_slate_or_final=bool(pos or after),r167=before,r168=after)
        if pos and not q.water:
            prior = log_prior(q,.88)
            evidence = q.signals[:,0]
            total = prior + evidence
            order = np.argsort(-total,kind='stable')
            truth_idx = next(int(i) for i in order if i in pos)
            rank = next(j for j,i in enumerate(order,1) if i in pos)
            if after != (rank if rank <= 25 else 0):
                raise ValueError('Frozen score does not reproduce official rank')
            row['full_r168_rank'] = rank
            row['prior_rank'] = next(j for j,i in enumerate(np.argsort(-prior,kind='stable'),1) if i in pos)
            row['fragment_score_rank'] = next(j for j,i in enumerate(np.argsort(-evidence,kind='stable'),1) if i in pos)
            if rank > 1:
                rival = int(order[0])
                prior_margin = float(prior[truth_idx]-prior[rival])
                fragment_margin = float(evidence[truth_idx]-evidence[rival])
                row.update(prior_margin_against_winner=prior_margin,
                           fragment_margin_against_winner=fragment_margin)
                with np.load(feature_paths(tag,name)[1]) as graph:
                    ranked_features = unit(graph['x'].astype(float))
                    diff = (ranked_features[truth_idx] - ranked_features[rival]) * graph_weights
                    if abs(diff.sum() - fragment_margin) > 1.e-8:
                        raise ValueError('Fragment contributions do not reproduce the score margin')
                    row['log_evidence_by_feature'] = dict(zip(graph['columns'].tolist(), diff.tolist()))
                outcome = 'fragment_prefers_truth' if fragment_margin > 1e-9 else (
                    'prior_prefers_truth' if prior_margin > 1e-9 else 'neither_prefers_truth')
                pair_counts[outcome] += 1
        rows[name] = row
    groups = {}
    for group in ['all','water_loss','other']:
        rr = [r for r in rows.values() if group == 'all' or r['group'] == group]
        if not rr:
            continue
        n = len(rr)
        reach = sum(r['reachable_in_slate_or_final'] for r in rr)
        hits = sum(bool(r['r168']) for r in rr)
        mrr = sum(reciprocal(r['r168']) for r in rr)/n
        components = {
            'outside_slate_and_output': (n-reach)/n,
            'reachable_but_outside_top25': (reach-hits)/n,
            'rank_discount_within_top25': hits/n-mrr,
        }
        if abs(mrr + sum(components.values())-1) > 1e-10:
            raise ArithmeticError('MRR losses must sum to one minus score')
        groups[group] = dict(n=n,reachable=reach,hits=hits,mrr=mrr,
                             candidate_union_ceiling=reach/n,
                             loss_to_one=components)
    save(scorecard.parent/'mathematical_limits.json',dict(panel=tag,
         grade_sha256=sha(scorecard), formula='1 - MRR = (N - reachable)/N + (reachable - hits)/N + hits/N - MRR',
         union_definition='Union of 280 pre-final candidates and the registered policy final 25 per query. It is a counterfactual upper bound on permutations of that union, including the 25 for water-loss spectra.',
         groups=groups, other_reachable_nonfirsts_vs_winner=dict(pair_counts),rows=rows))
    print(tag,groups['all'],dict(pair_counts),flush=True)


if __name__ == '__main__':
    RDLogger.DisableLog('rdApp.*')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('panel')
    parser.add_argument('scorecard',type=Path)
    args = parser.parse_args()
    diagnose(args.panel,args.scorecard)
