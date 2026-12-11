"""Recompute the published cohort measurements from the packaged row-level decisions."""
import gzip,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
raw=json.load(gzip.open(ROOT/'comparison_rows.json.gz'));saved=json.loads((ROOT/'result.json').read_text())
for arm,rows in raw.items():
    known=saved[arm]
    assert len(rows)==known['scans']
    assert len({r['key'] for r in rows})==known['keys']
    assert sum(bool(r['near']) for r in rows)==known['near']
    assert sum(any(m['match'] for m in r['near']) for r in rows)==known['near_spectral']
    assert sum(len(r['near'])==1 and r['near'][0]['full'] and r['near'][0]['match'] for r in rows)==known['unique_near_fullkey_spectral']
    assert sum(bool(r['far']) for r in rows)==known['same_peaks_other_precursor']
    for row in rows:
        for hit in row['near']+row['far']:
            assert hit['match']==(hit['n']>=4 and hit['coverage']>=.9 and hit['cosine']>=.995 and hit['ratio_agree']>=4)
cross=json.loads((ROOT/'cross_key.json').read_text())
for lib in ('May','official'):
    arm=cross[lib]
    assert len(arm['hits'])==arm['spectral_pairs']
    assert sum(r['ratio_agree']>=8 and r['cosine']>=.999 for r in arm['hits'])==arm['high_specificity_pairs']
print('Reproduced five source comparisons and both cross-identity sensitivity counts.')
