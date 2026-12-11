"""Replay published mass accuracy totals, optionally checking the frozen R174 heights."""
import argparse
import gzip
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def read(path):
    with gzip.open(path, 'rt') as stream:
        return json.load(stream)


def check(package):
    cells = read(ROOT / 'cells.json.gz')
    reported = json.loads((ROOT / 'result.json').read_text())
    for panel, rows in cells.items():
        result = reported[panel]
        assert len(rows) == result['cells']
        assert len({r['key'] for r in rows}) == result['n_molecules']
        for key in rows[0].keys() - {'key', 'program'}:
            assert math.isclose(sum(r[key] for r in rows), result[key], abs_tol=1e-8)
        for before_after in ('before', 'after'):
            assert math.isclose(result['mean_' + before_after + '_mDa'],
                    result['absolute_error_' + before_after + '_mDa'] / result['original_matches'])
        for old_new, label in [('original', 'before'), ('new', 'after')]:
            assert math.isclose(result['tight_' + label], result['inside_' + old_new] / result['original_matches'])
        predictions = read(ROOT / (panel + '_predictions.json.gz'))
        assert [(r['key'], r['program']) for r in rows] == [(r['key'], r['program']) for r in predictions]
        for r in predictions:
            assert len(r['height']) == len(r['mz'])
            assert all(a < b for a, b in zip(r['mz'], r['mz'][1:]))
        if package and panel != 'internal':
            prefix = 'dev' if panel == 'clean_dev' else 'historical'
            old = {(r['key'], r['program']):r for r in read(package/'results'/(prefix+'_spectra.json.gz')) if r['arm']=='R174'}
            for row in predictions:
                parent = old[row['key'], row['program']]
                assert row['height'] == parent['height']
                assert max(abs(x-y) for x, y in zip(row['mz'], parent['mz'], strict=True)) <= .0120000001
        print(panel, result['inside_original'], result['inside_new'], '/', result['original_matches'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('r174_release', type=Path, nargs='?')
    check(parser.parse_args().r174_release)
