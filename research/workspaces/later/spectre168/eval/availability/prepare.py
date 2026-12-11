"""Screen an explicitly separate, externally sourced stratum with no target labels available to rankers."""
import argparse
import gzip
import json
from pathlib import Path
from common162 import read, save, sha
from partition import is_confirmation_structure as old_reserve
import stage
P = Path(__file__).resolve().parent
BASE=P.parents[2]
PREV=BASE/'spectre166/external'
R167=BASE/'spectre167/next_holdout'
PROTOCOL=P/'protocol.json'
def stage_candidates():
    stage.ROOT=P
    stage.N=48
    stage.MAX_POOL=144
    stage.SALT=read(PROTOCOL)['salt']
    stage.reserved=lambda k: bool(k) and not old_reserve(k)
    stage.loadids=lambda name:set((PREV/name).read_text().splitlines())
    old_history=stage.hist
    def history():
        deny, exact, rounded, donor = old_history()
        for f in (PREV/'staged.json.gz',R167/'staged.json.gz'):
            with gzip.open(f) as stream: data=json.load(stream)
            deny.update(data)
            deny.update(r['norm'] for rs in data.values() for r in rs)
        for root in (BASE/'spectre166',BASE/'spectre167',BASE/'spectre168'):
            for f in [*root.glob('**/*training_keys.txt'),*root.glob('**/*candidate_keys.txt')]:
                if P not in f.parents:deny.update(f.read_text().splitlines())
        return deny,exact,rounded,donor
    stage.hist=history
    stage.main()
    data=read(P/'stage.json')
    data['stratum']='complement of R141 hash for raw and normalized keys'
    data['protocol_sha256']=sha(PROTOCOL)
    save(P/'stage.json',data)
def invoke(mode):
    if mode=='stage':return stage_candidates()
    if mode in ('precursor','physical','other'):
        import scan_check, reannotation, other_exposure
        m={'precursor':scan_check,'physical':reannotation,'other':other_exposure}[mode]
        m.ROOT=P;m.main();return
    if mode=='offers':
        import offers
        offers.P=P;offers.find();return
    if mode=='all_offers':
        import offers
        offers.P=P/'strict';offers.find();return
    if mode=='aliases':
        import identities
        identities.ROOT=P/'strict';identities.main();return
    if mode=='coarse':
        import coarse_history
        coarse_history.P=P;coarse_history.W=P/'strict';coarse_history.main();return
    if mode=='source':
        import source_full
        source_full.P=P;source_full.W=P/'strict';source_full.main();return
    if mode=='copy':
        import full_screen
        full_screen.P=P;full_screen.W=P/'strict';full_screen.main();return
    raise ValueError(mode)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('mode');invoke(a.parse_args().mode)
