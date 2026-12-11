"""Render the study after opening every registered primary scorecard."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read(p):
    return json.loads(p.read_text())


def number(v):
    return f'{v:.5f}'


def make_report():
    eval_dir = ROOT/'eval'
    out = ROOT/'deliver/SPECTRE_R168_ordinary_Enveda.md'
    tables = {t:read(eval_dir/'results'/t/'scorecard.json') for t in ('AR','AS','AT')}
    limits = {t:read(eval_dir/'results'/t/'mathematical_limits.json') for t in tables}
    dev = read(ROOT/'ranker/development.json')
    fit = read(ROOT/'calibration/training.json')
    as1 = tables['AS']['statistics']['all']['r168']
    secondary_as = read(eval_dir/'secondary/AS/scorecard.json')['statistics']
    wide = secondary_as['all']
    text = [
        '# SPECTRE R168 ordinary Enveda experiment',
        f"The prespecified primary scored **{number(as1['primary'])} MRR@25** across all 48 fresh structures. R167 scored {number(as1['baseline'])} on those same molecules. The change was {as1['delta']:+.5f} with a molecule-paired bootstrap 95% interval of [{number(as1['paired_bootstrap_95'][0])}, {number(as1['paired_bootstrap_95'][1])}].",
        f"The wider research branch reached **{number(wide['primary'])}**, with {wide['primary_top1']} firsts and {wide['primary_top25']} hits. Its change from R167 was {wide['delta']:+.5f}, with a paired 95% interval of [{number(wide['paired_bootstrap_95'][0])}, {number(wide['paired_bootstrap_95'][1])}]. The primary missed the 0.50000 gate. No Kaggle submission was made.",
        '## Frozen comparison',
        'The incumbent is R167. Its earlier 48-molecule result was 0.22502 on 168 scans. It retained 22 correct structures, ranked seven first, and could reach at most 22/48 = 0.45833 by reordering that fixed set. Of the 26 misses, 24 had verified witnesses in the original mass-compatible PubChem blocks. Two had unresolved source coverage.',
        'The one primary R168 policy, trained coefficients, feature definitions and source protocol were registered before the fresh predictions were graded. The 0.50000 submission gate applies to AS. AP and AQ were used to choose the method. AR had already been examined for the R167 error analysis. AT is a supplementary check on the original holdout hash slice.',
        '## Rankings',
    ]
    ranks=['| Ordinary Enveda cohort | Molecules | R167 MRR@25 | R168 MRR@25 | First places, old → new | Top-25 hits, old → new |',
           '|---|---:|---:|---:|---:|---:|']
    for t,role in [('AP','Earlier internal, development'),('AQ','Earlier July, development')]:
        b=dev['baseline'][t];a=dev['selected'][t]
        ranks.append(f"| {t} · {role} | {a['n']} | {number(b['mrr'])} | {number(a['mrr'])} | {b['top1']} → {a['top1']} | {b['hits']} → {a['hits']} |")
    for t,role in [('AR','Reopened July'),('AS','Fresh July, primary'),('AT','Fresh original reserve, supplementary')]:
        r=tables[t]['statistics']['all']['r168']
        ranks.append(f"| {t} · {role} | {r['n']} | {number(r['baseline'])} | {number(r['primary'])} | {r['baseline_top1']} → {r['primary_top1']} | {r['baseline_top25']} → {r['primary_top25']} |")
    text+=['\n'.join(ranks),
           f"On AS, {as1['improved']} ranks improved, {as1['harmed']} worsened and {as1['tied']} tied under the top-25 metric. R168 gained {as1['new_hits']} new hits and lost {as1['old_hits_lost']} old hits. {tables['AS']['scans']} spectra contributed to the 48 molecule-level ranks.",
           '## What the score measures',
           'When a candidate is absent from the scored set, its reciprocal rank is zero however well the remaining molecules are ordered. For each group below, R counts correct identities available in the union of its 280-candidate slate and its final output, H counts top-25 hits, and N counts all molecules. The maximum score obtainable by permuting that union is R/N.',
           r'$$1-\mathrm{MRR@25}=\frac{N-R}{N}+\frac{R-H}{N}+\left(\frac{H}{N}-\mathrm{MRR@25}\right).$$',
           'From left to right, the three losses count missing identities, available identities ranked outside 25, and the reciprocal-rank discount for hits below first place.']
    stages=['| AS group | Molecules | Reachable | Hits | Firsts | MRR@25 | Ceiling |',
            '|---|---:|---:|---:|---:|---:|---:|']
    for g,lab in [('all','All'),('water_loss','Observed water-loss precursor'),('other','Other precursor observations')]:
        q=limits['AS']['groups'][g];a=tables['AS']['statistics'][g]['r168']
        stages.append(f"| {lab} | {q['n']} | {q['reachable']} | {q['hits']} | {a['primary_top1']} | {number(q['mrr'])} | {number(q['candidate_union_ceiling'])} |")
    loss=limits['AS']['groups']['all']['loss_to_one']
    witnessed=read(eval_dir/'results/AS/stage_provenance.json')['groups']['all']
    if witnessed['union_reachable'] != limits['AS']['groups']['all']['reachable']:
        raise ValueError('Independently calculated reachable counts disagree')
    text += ['\n'.join(stages),
             f"On the fresh panel, loss from correct molecules outside the candidate set was {number(loss['outside_slate_and_output'])}. Available answers below the top 25 cost {number(loss['reachable_but_outside_top25'])}. Nonfirst hits cost the remaining {number(loss['rank_discount_within_top25'])}.",
             f"Of {witnessed['missing_from_union']} AS molecules missing from the usable set, {witnessed['missing_from_union_with_verified_upstream_witness']} had verified correct structures in the original mass-compatible PubChem blocks. For the unresolved lookups, catalog coverage remains unknown.",
             '## The new scoring layer',
             'For molecules without an annotated water-loss precursor, SPECTRE gives each candidate a prior probability from its ranks across retrieval methods. The old top-25 list receives 88% of the prior mass. The available alternative routes share the rest. Each route distributes its mass proportional to rank raised to −1.35. The reranker adds calibrated fragment evidence to the log prior and sorts the candidates by that total.',
             r'$$S(c)=\log\pi(c)+\beta^\top z(c).$$',
             'The evidence compares measured product peaks with graph fragments of the proposed structure and its rivals. A common peak contributes little discrimination. Additional terms measure support for nested graph fragments, recurrence across collision energies and nearby off-peak matches. The MS/MS measurements constrain which peaks a candidate can explain. Nesting identifies a possible structural relationship between two fragments. Establishing a fragmentation sequence would require further evidence.',
             f"Reference calibration used 449 measured structures with same-formula rivals. A separate test held out {fit['holdout']['all']['n']} entire formula groups, with zero cross-fold candidate identity overlap. On these small comparison sets, raw fragment scoring reached {number(fit['holdout']['all']['raw_mrr'])} MRR and calibrated scoring reached {number(fit['holdout']['all']['calibrated_mrr'])}. The final coefficients used all 449 cases before ordinary Enveda testing.",
             'If any spectrum for a molecule has an annotated water-loss precursor, the selected rule compares observed product-ion and neutral-loss patterns with a reference bank of 65,627 real spectra from 14,434 structures. It reranks the retained candidates and can admit up to three additional molecules from the broader search. Model selection examined graph-only, transformed-precursor, learned residual, blended and protected-admission alternatives on AP and AQ.',
             'Probabilistic scoring of structure fragmentation against measured spectra has precedent in [MolDiscovery, Nature Communications (2021)](https://www.nature.com/articles/s41467-021-23986-0). The measurements here come from SPECTRE.',
             '## Generalization and provenance',
             'AS contains 48 ordinary July Enveda commercial standards drawn from the complementary historical hash stratum. The original reserve supplied nine for AT. Selection excluded earlier May and public Kaggle training identities, explicit reference-bank identities, examined candidate sets and duplicate acquisitions. The underlying chemical catalog is the search database, so it can contain the right molecules. The team could verify recorded training provenance. Historical models distributed only as coefficients leave some upstream exposure untraceable.',
             'Thirty of the 48 AS molecules had water-loss observations, including 29 observed exclusively under those adducts. All 1,153,785 released public competition training spectra labeled Enveda had zero explicit water-loss adduct annotations in that file. The hidden competition mixture is unknown. The AS score describes this prospective sample of ordinary standards.',
             'The independent evidence archive contains sealed predictions, selected truth, case ranks, stage membership and organizer-score reproduction. Companion method files preserve the priors, graph features, weights, failed branches and original R167 limits.']
    second = ROOT/'pools/broad/policy.json'
    chosen = read(second)
    checks = []
    for t in ('AP','AQ'):
        r = chosen['development_metrics'][t][chosen['chosen']]
        checks.append(f"| {t} · development | {number(r['mrr'])} | {r['top1']} | {r['top25']} |")
    for t in ('AR','AS','AT'):
        file = eval_dir/'secondary'/t/'scorecard.json'
        if file.is_file():
            r = read(file)['statistics']['all']
            checks.append(f"| {t} · {'reopened' if t=='AR' else 'fresh secondary'} | {number(r['primary'])} | {r['primary_top1']} | {r['primary_top25']} |")
    text += ['## Wider search and fragment scoring',
             'A second policy pools the first thousand candidates from each of five retrieval routes, deduplicates chemical identities, and computes structural evidence across the combined pool. It scores mass-compatible fragments generated from both sides of a single nonring bond cut. Each observed ion is weighted using its intensity, recurrence, support among competing structures and off-mass controls. Forward and measured-reference rank agreement supplies a separate part of the score.',
             'The coefficients were frozen using AP and AQ before this branch was evaluated on AR. The secondary registration came after the historical primary AR result and before any fresh outcomes. The submission decision still uses the original AS primary.',
             '\n'.join(['| Cohort | Wider-branch MRR@25 | First | Top 25 |','|---|---:|---:|---:|',*checks]),
             'Cross-panel ablations on AP and AQ quantify the source of the gain. Retrieval-route agreement alone gave 0.50164 and 0.25125. Adding the fragment features gave 0.51582 and 0.25503. Restricting the final choices to the 280 candidates after computing the wider evidence yielded identical development MRR and top-25 counts. The wider pool exposed nine more correct identities on AQ, yet this scoring function promoted none of those nine into its top 25.']
    text += ['## What the broader search changed on fresh molecules',
             'On AS, five-route retrieval reached 29 of 48 correct structures, up from 17 in the registered pool. The wider branch put 14 in the top 25, all drawn from candidates already present in the smaller pool. Of the 12 freshly recovered identities, one reached the top 50 and two reached the top 100. Their median full rank was 572. On AS016 the registered layer promoted a candidate from input position 225 to output rank 5. This single recovery contributed 0.00417 of the 0.00471 primary gain.',
             'Water-loss cases account for 10 of the 15 reachable identities left below rank 25 by the wider branch. Of 30 such molecules it found 13, ranked three in the top 25 and zero first, for MRR@25 of 0.03000. On the other 18, it found 16, ranked 11 in the top 25 and six first, for 0.39054. The nine-molecule original reserve favored the registered primary over the wider branch, 0.12731 to 0.05467.',
             'Across the 12 newly retrieved molecules, the full ranks ranged from 29 to 2,036. We reconstructed the score of each correct structure and the score of its 25th-ranked rival from the frozen coefficients. The median deficit was 3.49 log-score units. The old-rank prior favored the cutoff candidate by a median 2.44 units, and retrieval-route evidence favored it by 0.80. The graph-fragment evidence was nearly neutral at −0.005. These medians are computed separately. For each molecule the component scores sum to its exact margin.',
             'We then returned to development data and removed the extra depth penalty for candidates outside 280, keeping the same fitted fragment and route weights. AP fell from 0.51582 to 0.50771, with one new hit and two hits lost. AQ stayed at 0.25503. Although deeper candidates occupied 351 of its 1,200 prediction slots, zero of the nine newly accessible truths entered the top 25. This post-grade development test identifies the limit of simply relaxing the prior. An evidence term that distinguishes the right deep candidate from its closest rivals remains necessary.',
             'Holding the 29 accessible identities fixed gives a ceiling of 29/48 = 0.60417. To break 0.50000 on this panel, SPECTRE needs a reciprocal-rank sum above 24. Even to reach it, the model needs at least 19 first places if all the other reachable answers come second. It recorded six. A perfect 1.0000 would require recovering every one of the remaining 19 molecules and placing all 48 first.']
    example = limits['AR']['rows']['AR029']
    if example.get('fragment_score_rank') == 1 and example.get('full_r168_rank') == 3:
        text += ['## A measured limit of the formula',
                 f"On reopened molecule AR029 the fragment term alone placed the correct structure first of 280. The old-rank prior favored the wrong leader by {abs(example['prior_margin_against_winner']):.2f} log units. The fragment evidence favored the correct structure by only {example['fragment_margin_against_winner']:.2f}, leaving it third. Seven reachable non-first molecules on AR had fragment evidence favoring the truth over the final winner, while the prior kept the winner ahead.",
                 'These cases isolate a testable next question. Learn from development molecules when the evidence warrants discounting the old rank, and measure whether the additional first places outweigh first places lost. For water-loss spectra, first measure verified correct-identity survival at increasing search depths, then compare rerankers on identical candidate lists. These two tests address different terms in the error decomposition above.']
    out.write_text('\n\n'.join(text)+'\n')
    return out

if __name__ == '__main__':
    print(make_report())
