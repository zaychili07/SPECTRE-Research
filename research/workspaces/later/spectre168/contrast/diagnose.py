"""Count numerical indistinguishability in the standalone, untrained physics layer."""
import argparse
from pathlib import Path
import numpy as np
from common162 import read,sha,save

def inspect(folder):
    manifest=read(folder/'manifest.json');total=0;rows_affected=0;group_pairs=0;head_tied=0
    for c,digest in manifest['files'].items():
        path=folder/(c+'.npz')
        if sha(path)!=digest:raise ValueError('Changed features')
        with np.load(path) as z:x=z['x']
        _,group,counts=np.unique(x,axis=0,return_counts=True,return_inverse=True)
        total+=len(x);rows_affected+=int(np.sum(counts[counts>1]));group_pairs+=int(np.sum(counts*(counts-1)//2))
        head_tied+=int(counts[group[0]]>1)
    return dict(cases=len(manifest['files']),scored_identities=total,rows_with_bitwise_equal_eight_feature_rival=rows_affected,
                tied_pairs=group_pairs,queries_with_a_physical_feature_tie_for_incumbent_first=head_tied,
                manifest=sha(folder/'manifest.json'))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
    save(a.out,inspect(a.folder))
