"""Verify every research-kit file and optionally the input dependencies after restoration."""
import argparse
import hashlib
import json
from pathlib import Path

BASE = Path(__file__).resolve().parents[2]


def digest(path):
    with path.open('rb') as handle:
        return hashlib.file_digest(handle, 'sha256').hexdigest()


def check(mapping):
    for name, expected in mapping.items():
        path = BASE / name
        if not path.is_file() or digest(path) != expected:
            raise SystemExit('Missing or changed file: ' + name)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--parents', action='store_true')
    args = parser.parse_args()
    manifest = json.loads((BASE / 'SPECTRE_R168_FILES.json').read_text())
    check(manifest)
    registration = json.loads((BASE / 'spectre168/eval/primary_registration.json').read_text())
    check(registration['policy_sha256'])
    if args.parents:
        inherited = json.loads((BASE / 'spectre168/release/parent_inputs.json').read_text())
        check(inherited['required_research_files'])
    print(f'Verified {len(manifest)} research-kit files and {len(registration["policy_sha256"])} registered policy components.')
