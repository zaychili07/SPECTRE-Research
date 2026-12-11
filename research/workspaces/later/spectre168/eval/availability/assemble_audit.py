"""Build a blinded data-audit staging universe, preserving the original hash stratum separately."""
import gzip,json
from pathlib import Path
from common162 import read,save,sha
from partition import is_confirmation_structure as reserved
P=Path(__file__).resolve().parent
BASE=P.parents[2];OLD=BASE/'spectre166/external';NEXT=BASE/'spectre167/next_holdout'
def gz(p):
    with gzip.open(p,'rt') as f:return json.load(f)
def all_excluded(paths):
    bad=set()
    for p in paths:bad.update(read(p)['excluded'])
    return bad
def main():
    known=set()
    for p in (OLD/'panel/answers.json',OLD/'full_panel/answers.json',NEXT/'full_panel/private/answers.json',BASE/'spectre166/panel/answers.json'):
        known.update(x for g in read(p).values() for x in [g['key'],*g['raw_keys']])
    first=gz(OLD/'staged.json.gz');b1=all_excluded([OLD/(k+'.json') for k in ['identity_audit','scan_audit','calibration_candidate_audit','reannotation','other_exposure']])
    prev=gz(NEXT/'strict/staged.json.gz');b2=all_excluded([NEXT/(k+'.json') for k in ['offers','scan_audit','reannotation','other_exposure']]+[NEXT/'strict'/(k+'.json') for k in ['identity_audit','public_full','may_audit','coarse_decoys']])
    left=lambda d,x:{k:r for k,r in d.items() if k not in x and not {k,r[0]['norm']}&known}
    a,b=left(first,b1),left(prev,b2)
    assert len(a)==4 and len(b)==5
    complement=gz(P/'staged.json.gz'); assert len(complement)==144
    assert not ((set(a)|set(b))&set(complement)) and not set(a)&set(b)
    combined={**a,**b,**complement}
    assert all(reserved(k) and reserved(r[0]['norm']) for k,r in (a|b).items())
    assert all(not reserved(k) and not reserved(r[0]['norm']) for k,r in complement.items())
    out=P/'strict/staged.json.gz'
    with gzip.open(out,'wt') as f:json.dump(combined,f,separators=(',',':'))
    save(P/'audit_universe.json',dict(original_R166_nominees=len(a),original_R167_nominees=len(b),complementary=len(complement),stage_sha256=sha(out),salt=read(P/'protocol.json')['salt'],supplementary='Original R141 reserve leftovers, evaluated only as an explicitly separate small supplementary set if they survive all current guards. No scores combined.'))
    print('Audit universe',len(complement),len(a)+len(b),flush=True)
if __name__=='__main__':main()
