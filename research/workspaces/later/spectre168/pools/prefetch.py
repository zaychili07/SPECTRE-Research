"""Run the unchanged slate selectors with one sorted catalog pass per stage.

The catalog's compressed blocks span multiple queries. Warming only the likely CID
windows across molecules removes repeated decoding without changing any ranking.
Unknown CIDs use the standard reader. This driver never reads target identities.
"""
from pathlib import Path
import argparse
import numpy as np
import augment
import build
from common162 import save, sha
from retrieval148 import StructureReader


class CachedReader:
    def __init__(self, path, sources, columns):
        self.reader = StructureReader(path)
        ids = set()
        for source in sources:
            with np.load(source) as arrays:
                for key in columns:
                    ids.update(map(int, arrays[key][:160]))
        self.cached = build.sorted_decode(self.reader, ids)

    def smiles(self, cid):
        if cid in self.cached:
            return self.cached[cid]
        return self.reader.smiles(cid)


def run(stage, tag, work, head, measured):
    if stage == 'core':
        historical = build.SPECS.get(tag, (None, None, None))[2]
        where = historical or build.HERE/tag/'coarse'
        build.StructureReader = lambda path: CachedReader(path, sorted(where.glob('*.npz')), build.ROUTES)
        build.run(tag, work, head, historical)
        dest = build.HERE/tag
    else:
        augment.StructureReader = lambda path: CachedReader(path, sorted(measured.glob('*.npz')), ('cid','local_cid'))
        augment.run(tag, work, measured)
        dest = build.HERE/'augmented'/tag
    save(dest/'prefetch.json',dict(driver_sha256=sha(__file__),manifest_sha256=sha(dest/'manifest.json')))


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('stage', choices=('core','augmented'))
    p.add_argument('tag')
    p.add_argument('--input',required=True,type=Path)
    p.add_argument('--head', type=Path)
    p.add_argument('--measured', type=Path)
    a=p.parse_args()
    if a.stage=='core' and not a.head: p.error('Core requires --head')
    if a.stage=='augmented' and not a.measured: p.error('Augmented requires --measured')
    run(a.stage,a.tag,a.input,a.head,a.measured)
