"""Wait for complete upstream candidate features before applying a registered policy."""
import argparse
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
from common162 import cases, read_orders
from vertex import ROOT, STUDY, feature_paths


def wait_for_features(tag):
    primary = tag == 'AS'
    count = 48 if primary else 9
    panel = 'full_panel' if primary else 'original_full_panel'
    mask = STUDY / 'eval/availability' / panel / 'masked.parquet'
    ids = sorted(cases(mask))
    if len(ids) != count:
        raise ValueError('Wrong panel size')
    ranks = [STUDY/'wide'/tag/'admission.csv',STUDY/'dehydrated/orders/augmented'/tag/'admit_full.csv']
    while True:
        paths = [p for q in ids for p in feature_paths(tag,q)]
        if all(p.is_file() for p in ranks+paths):
            try:
                for p in ranks:
                    if sorted(read_orders(p)) != ids:
                        raise ValueError('Upstream rankings incomplete')
                for p in paths:
                    with np.load(p) as z:
                        if len(z['sm']) < 25:
                            raise ValueError('Upstream slate incomplete')
                break
            except (ValueError, EOFError, OSError):
                pass
        time.sleep(3)
    subprocess.run([sys.executable,ROOT/'run.py','predict','--panel',tag,'--mask',mask],check=True)

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('panel',choices=['AS','AT'])
    wait_for_features(parser.parse_args().panel)
