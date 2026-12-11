"""Remove the retrieval-depth penalty just outside the 280-slate on AP/AQ development."""
import numpy as np
from attribution import HERE, load, weights, stats
from common162 import read, save, sha


def match_rank(order, target):
    hit = np.flatnonzero(target[order[:25]])
    return int(hit[0]) + 1 if len(hit) else 0


def changes(old, new):
    return dict(lost_firsts=sum(a == 1 and b != 1 for a,b in zip(old,new)),
                gained_firsts=sum(a != 1 and b == 1 for a,b in zip(old,new)),
                lost_hits=sum(a != 0 and b == 0 for a,b in zip(old,new)),
                gained_hits=sum(a == 0 and b != 0 for a,b in zip(old,new)))


def main():
    folds = {tag:load(tag) for tag in ('AP', 'AQ')}
    policy = read(HERE/'policy.json')
    results = {}
    for train, test in [('AQ','AP'), ('AP','AQ')]:
        rows, excluded = folds[test]
        w = weights(folds[train][0], excluded, list(range(10)))
        before, neutral, incumbent, broad_hits = [], [], [], []
        slots = 0
        for prior, x, keys, target, augmented in rows:
            model = x @ w
            current = prior + model
            altered = current.copy()
            altered[~augmented] = -np.log(26.) + model[~augmented]
            assert np.array_equal(altered[augmented], current[augmented])
            old = np.argsort(-current, kind='stable')
            new = np.argsort(-altered, kind='stable')
            before.append(match_rank(old, target))
            neutral.append(match_rank(new, target))
            incumbent.append(match_rank(np.arange(25), target))
            slots += np.count_nonzero(~augmented[new[:25]])
            if target.any() and not target[augmented].any():
                broad_hits.append((before[-1], neutral[-1]))
        base = stats(before)
        reg = policy['development_metrics'][test]['physical_and_sources/full']
        assert abs(base['mrr25'] - reg['mrr']) < 1.e-12
        assert (base['top1'],base['top25']) == (reg['top1'],reg['top25'])
        results[test] = dict(r167=stats(incumbent), frozen_broad=base, neutral_outsider_prior=stats(neutral),
                             changed_vs_frozen_broad=changes(before, neutral), changed_vs_r167=changes(incumbent,neutral),
                             broad_only_truths=len(broad_hits), newly_top25_broad_only=sum(a==0 and b>0 for a,b in broad_hits),
                             broad_only_frozen_top25=sum(a>0 for a,b in broad_hits), slots_given_to_broad_only=int(slots))
    save(HERE/'development_neutral_prior.json',dict(
        intervention='For candidates outside the 280 only, replace depth-dependent prior with -log(26). AP/AQ diagnostic only, using exactly the same opposite-panel coefficients as development_attribution.',
        unchanged_policy_sha256=sha(HERE/'policy.json'), attribution_source_sha256=sha(HERE/'attribution.py'),
        program_sha256=sha(__file__), result=results))
    print(results,flush=True)


if __name__=='__main__':main()
