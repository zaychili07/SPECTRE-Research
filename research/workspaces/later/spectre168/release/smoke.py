"""Test two measured training cases under the frozen graph and scorer with reference round trips."""
import argparse
import gzip
import json
from pathlib import Path

import numpy as np
from rdkit import RDLogger
from chemical import example

ROOT = Path(__file__).resolve().parents[1]


def scores():
    with gzip.open(ROOT / 'calibration/comparisons.json.gz', 'rt') as f:
        queries = json.load(f)
    with np.load(ROOT / 'calibration/model.npz') as f:
        weights = f['all_examples']
    out = {}
    for kind in ['intact', 'water']:
        q = next(x for x in queries if x['kind'] == kind and len(x['sm']) > 1)
        x, _, raw = example(q)
        out[kind] = {'candidates': len(x), 'raw': raw.tolist(), 'calibrated': (x @ weights).tolist()}
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--record', action='store_true')
    args = parser.parse_args()
    RDLogger.DisableLog('rdApp.*')
    target = ROOT / 'release/smoke_reference.json'
    actual = scores()
    if args.record:
        target.write_text(json.dumps(actual, indent=2) + '\n')
    else:
        expected = json.loads(target.read_text())
        for kind, results in actual.items():
            assert results['candidates'] == expected[kind]['candidates']
            for name in ('raw', 'calibrated'):
                np.testing.assert_allclose(results[name], expected[kind][name], rtol=1e-6, atol=1e-7)
        print('Verified intact and dehydrated measured-source scores.')


if __name__ == '__main__':
    main()
