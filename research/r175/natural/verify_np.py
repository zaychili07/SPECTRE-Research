"""Replay the sealed public natural-product rankings and optionally run the organizer metric."""
from pathlib import Path
from collections import Counter
import argparse
import gzip
import hashlib
import json
import math

DIR = Path(__file__).parent
ARMS = ('parent', 'parent_profile', 'source', 'source_profile', 'coconut')

def read(name):
    path = DIR / name
    if path.suffix == '.gz':
        with gzip.open(path, 'rt') as file:
            return json.load(file)
    return json.loads(path.read_text())

def check_hash(name, digest):
    actual = hashlib.sha256((DIR / name).read_bytes()).hexdigest()
    if actual != digest:
        raise ValueError(f'{name}: checksum mismatch')

def check_organizer(forecasts, truth, certificate, shuffled, groups):
    import pandas as pd
    from functools import lru_cache
    import official_metric as metric
    metric.install_dependencies()
    for function in ('heavy_atom_composition', 'canonicalize_smiles_to_ik14'):
        setattr(metric, function, lru_cache(120000)(getattr(metric, function)))
    def score(orders):
        ids = [q for q, smiles in orders.items() if smiles]
        solution = pd.DataFrame([(q, ','.join(truth[q]['smiles'])) for q in ids], columns=['molecule_id','smiles'])
        guesses = pd.DataFrame([(q, ';'.join(orders[q])) for q in ids], columns=solution.columns)
        return metric.score(solution, guesses, 'molecule_id', max_rank=25) * len(ids) / len(orders) if ids else 0.
    for arm in ('mass','mass_source'):
        orders={q:r[arm] for q,r in read('mass_forecasts.json.gz').items()}
        assert math.isclose(score(orders),read('mass_control.json')[arm]['score'],abs_tol=1e-12)
    for arm in ARMS:
        orders = {q: r['head'][arm] for q, r in forecasts.items()}
        assert math.isclose(score(orders), certificate['stats']['all']['metrics'][arm]['mrr25'], abs_tol=1e-12)
    ids=groups['overlap_paths']
    clean=[q for q,v in ids.items() if not any(v.values()) and q in shuffled]
    for arm, name in [('parent','parent_shuffle'),('source','source_shuffle')]:
        orders={q:shuffled[q]['head'][arm] for q in clean}
        assert math.isclose(score(orders),groups['cohorts']['clean_with_control']['result'][name]['mrr25'],abs_tol=1e-12)

def main(run_organizer):
    lock = read('forecast_lock.json')
    for key, name in [('code','np_study.py'), ('protocol','protocol.md'), ('public_inputs','np_inputs.json.gz'), ('forecasts','np_forecasts.json.gz')]:
        check_hash(name, lock[key])
    controls = read('shuffled_lock.json')
    for key, name in [('code','controls.py'),('protocol','controls_protocol.md'),('base','np_forecasts.json.gz'),('shuffled','shuffled_forecast.json.gz')]:
        check_hash(name, controls[key])
    mass_lock=read('mass_lock.json')
    for key,name in [('code','mass_control.py'),('protocol','mass_control_protocol.md'),('forecasts','mass_forecasts.json.gz'),('base','np_forecasts.json.gz')]:
        check_hash(name,mass_lock[key])
    certificate, forecasts = read('np_result.json'), read('np_forecasts.json.gz')
    observations, truth = read('np_inputs.json.gz'), read('np_labels.json.gz')
    groups, shuffled = read('controls.json'), read('shuffled_forecast.json.gz')
    ids = sorted(certificate['cases'])
    assert ids == sorted(truth) == sorted(forecasts) == sorted(observations)
    assert len(ids) == certificate['molecules'] == 250
    assert sum(map(len,observations.values())) == certificate['scans'] == 1184
    assert sum(forecasts[q]['profile'] for q in ids) == 135
    for key, counts in groups['training_identity_overlap'].items():
        assert sum(o[key] for o in groups['overlap_paths'].values()) == counts
    for q, control in shuffled.items():
        donor=control['donor']
        assert donor != q and forecasts[donor]['sig'] == forecasts[q]['sig']
    for a in ARMS:
        ranks = [certificate['cases'][q]['ranks'][a] for q in ids]
        actual = sum((1/r if r else 0) for r in ranks)/len(ranks)
        expected = certificate['stats']['all']['metrics'][a]
        assert math.isclose(actual,expected['mrr25'],abs_tol=1e-12)
        assert Counter(ranks)[1] == expected['first']
        assert sum(r>0 for r in ranks) == expected['top25']
        print(f"{a:16}  MRR@25 {actual:.6f}  first {expected['first']}  top25 {expected['top25']}")
    for name,metrics in read('mass_control.json').items():
        ranks=[metrics['ranks'][q] for q in ids]
        assert math.isclose(sum(1/r if r else 0 for r in ranks)/len(ids),metrics['score'],abs_tol=1e-12)
        print(f"{name:16}  MRR@25 {metrics['score']:.6f}  first {metrics['first']}  top25 {metrics['top25']}")
    commercial=read('commercial_lock.json')
    check_hash('commercial_control.py',commercial['code'])
    check_hash('commercial_forecasts.json.gz',commercial['forecasts'])
    for panel,data in read('commercial_control.json').items():
        for method in ('parent','source'):
            result=data['metrics'][method]
            assert math.isclose(sum(result['rr'])/data['n'],result['score'],abs_tol=1e-12)
    if run_organizer:
        check_organizer(forecasts,truth,certificate,shuffled,groups)
        print('Organizer scorer reproduced five primary scores, two mass controls and two matched-condition controls.')

if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--organizer',action='store_true',help='requires RDKit 2026.3.3, numpy and pandas')
    main(parser.parse_args().organizer)
