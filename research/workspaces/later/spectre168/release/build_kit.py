"""Package the fixed R168 research overlay, derived training fixtures and development evidence."""
import hashlib
import json
import zipfile
from pathlib import Path

RELEASE = Path(__file__).resolve().parent
BASE = RELEASE.parents[1]
STUDY = RELEASE.parent
DEST = STUDY / 'deliver/SPECTRE_R168_research_kit_v2.zip'
PROGRAM = {'.py', '.cpp', '.so', '.sh', '.md', '.json', '.npz', '.gz', '.csv', '.txt'}
BRANCHES = ['calibration', 'contrast', 'contrast/swap', 'dehydrated', 'pools', 'pools/broad', 'ranker', 'wide']
PARENT_FILES = ['spectre167/deliver/SPECTRE_R167_release_files.md', 'spectre166/competition/kit/ORIGINALS.md',
                'spectre166/competition/kit/SPECTRE_R166_DOWNLOADS.md', 'spectre166/competition/kit/restore_manifest.json',
                'spectre166/competition/requirements.txt', 'spectre151/environment.sh',
                *(f'spectre{k}/env.sh' for k in range(152, 157))]
DIRECT_PARENTS = ['spectre165/prospective/env.sh', 'spectre165/env.sh', 'spectre166/env.sh', 'spectre163/env.sh', 'spectre162/env.sh',
                  'spectre162/tree162.py', 'spectre162/graph162.py', 'spectre162/grade162.py', 'spectre163/data163.py',
                  'spectre167/projection/fit.py', 'spectre167/projection/predict.py', 'spectre167/rescue/env.sh', 'spectre167/rescue/run.py',
                  'spectre167/projection/lock.json', 'spectre167/adduct/training_keys.txt', 'spectre163/work/catalog/catalog.json',
                  'spectre167/adduct/orders/internal/strong.csv','spectre167/adduct/orders/external/strong.csv',
                  *(f'{panel}/{f}' for panel in ('spectre166/panel', 'spectre166/external/full_panel') for f in ('masked.parquet', 'answers.json', 'index/fronts.json.gz'))]
ARCHIVES = ['spectre166/competition/kit/SPECTRE_R166_Kaggle_setup.zip','spectre166/deliver/SPECTRE_R166_ranking_study.zip',
            'spectre167/deliver/SPECTRE_R167_pruning_experiments.zip','spectre167/confirmation/deliver/SPECTRE_R167_fresh_confirmation.zip',
            'spectre167/deploy/SPECTRE_R167_Kaggle_patch.zip']


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def write(path, data):
    path.write_text(json.dumps(data, sort_keys=True, indent=2) + '\n')


def inherited():
    fixed = json.loads((STUDY / 'dehydrated/release_manifest.json').read_text())['inherited_primary_direct_dependencies']
    files = {row['path']: row['sha256'] for row in fixed}
    files.update({key: sha(BASE / key) for key in DIRECT_PARENTS})
    assets = json.loads((BASE / PARENT_FILES[3]).read_text())
    acquisition = json.loads((STUDY / 'wide/reference.json').read_text())
    return {'required_research_files': files, 'parent_archives': {name: sha(BASE / name) for name in ARCHIVES},
            'runtime_manifest': PARENT_FILES[3], 'parent_runtime_supplement': assets['volumes'],
            'optional_rebuild_inputs': {'/tmp/r165-21346580-enveda-180-filtered.jsonl.gz': acquisition['source_sha256'],
                                        'spectre163/work/measured.parquet': sha(BASE / 'spectre163/work/measured.parquet')},
            'original_spectral_source': 'https://doi.org/10.5281/zenodo.21346580',
            'fingerprints': 'Panel-specific exact direct-window Morgan arrays can be rebuilt from the mass catalog.'}


def selection():
    register = json.loads((STUDY / 'eval/primary_registration.json').read_text())
    chosen = {BASE / key for key in register['policy_sha256']}
    for key, wanted in register['policy_sha256'].items():
        if sha(BASE / key) != wanted:
            raise RuntimeError('Registered policy changed: ' + key)
    chosen.update(BASE / key for key in PARENT_FILES)
    chosen.update({STUDY / 'env.sh', *(p for p in RELEASE.glob('*') if p.is_file())})
    for branch in BRANCHES:
        chosen.update(p for p in (STUDY / branch).glob('*') if p.is_file() and p.suffix in PROGRAM)
    # Development artifacts carry aggregate results and hash receipts. Rebuild heavy row arrays from the inputs.
    for branch in BRANCHES:
        for p in (STUDY / branch).rglob('*'):
            if not p.is_file() or p.suffix not in {'.csv', '.json'}:
                continue
            rel = p.relative_to(STUDY / branch)
            if set(rel.parts) & {'AS', 'AT', 'cache', 'smoke', 'deploy', '__pycache__'}:
                continue
            if not any(tag in rel.parts for tag in ('AP','AQ','AR')):
                if p.name.startswith('development'):
                    chosen.add(p)
                continue
            if p.suffix == '.json' or 'AR' not in rel.parts:
                chosen.add(p)
    for name in ['eval/R167_frozen_limits.json', 'eval/parent_archive_verification.json', 'eval/primary_registration.json',
                 'eval/README.md', 'eval/fingerprint_cache.py', 'eval/freeze.py', 'eval/register.py', 'eval/judge.py',
                 'eval/availability/protocol.json', 'eval/availability/README.md', 'diagnostics/limits.py']:
        chosen.add(STUDY / name)
    for p in (STUDY / 'deploy').glob('*'):
        if p.is_file() and p.suffix in {'.py', '.md', '.json', '.ipynb'}:
            chosen.add(p)
    return sorted(chosen)


def put(z, path, contents, packed=True):
    entry = zipfile.ZipInfo(path, date_time=(1980, 1, 1, 0, 0, 0))
    entry.external_attr = (0o100755 if path.endswith('.sh') else 0o100644) << 16
    entry.compress_type = zipfile.ZIP_DEFLATED if packed else zipfile.ZIP_STORED
    z.writestr(entry, contents)


def main():
    write(RELEASE / 'parent_inputs.json', inherited())
    paths = selection()
    output = DEST.with_suffix('.part')
    digest = {}
    with zipfile.ZipFile(output, 'w') as z:
        for p in paths:
            rel = p.relative_to(BASE).as_posix()
            if 'AS' in p.parts or 'AT' in p.parts or p.name.startswith(('AS0','AT0')) or 'private' in p.parts or 'masked.parquet' in p.name:
                raise ValueError('Out-of-scope member: ' + rel)
            data = p.read_bytes()
            digest[rel] = hashlib.sha256(data).hexdigest()
            put(z, rel, data, p.suffix not in {'.npz', '.gz'})
        put(z, 'SPECTRE_R168_FILES.json', (json.dumps(digest, sort_keys=True, indent=2)+'\n').encode())
    with zipfile.ZipFile(output) as z:
        if z.testzip() or any(hashlib.sha256(z.read(p)).hexdigest() != h for p,h in digest.items()):
            raise ValueError('File integrity or compression verification failed')
    output.replace(DEST)
    print(f'{DEST}: {len(digest)} members plus hash manifest, {DEST.stat().st_size:,} bytes; SHA-256 {sha(DEST)}')


if __name__ == '__main__':
    main()
