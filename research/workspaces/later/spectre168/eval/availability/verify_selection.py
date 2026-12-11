"""Independently verify the sealed masks and measured July calibration/reference donor exposures."""
import gzip
import json
import re
from collections import Counter,defaultdict
from pathlib import Path

import pyarrow.parquet as pq
from common162 import identity,read,save,sha
from data163 import within_training_partition
from panel155 import flexible_print
from partition import is_confirmation_structure
from reannotation import RT,IM,CE

P=Path(__file__).resolve().parent
BASE=P.parents[2]
RAW=re.compile(rb'"inchikey"\s*:\s*"([A-Z]{14})-')

def main():
    pre=read(P/'source_receipt.json')
    lock=P.parent/'primary_registration.json'
    registered=read(lock)
    assert all(sha(BASE/n)==h for n,h in registered['policy_sha256'].items())
    source=Path('/tmp/r165-21346580-enveda-180-filtered.jsonl.gz')
    assert sha(source)==read(BASE/'spectre168/wide/reference.json')['source_sha256']
    by=defaultdict(list);scans=set();structures=set();titles=set();cases=set();panels={};which={};nominated=json.load(gzip.open(P/'strict/staged.json.gz'))
    for folder in ('full_panel','original_full_panel'):
        root=P/folder;spec=read(root/'split.json');public=pre['panels'][spec['stratum']];ans=read(root/'private/answers.json');pro=read(root/'private/provenance.json')
        assert sha(root/'split.json')==public['split_sha256'] and sha(root/'masked.parquet')==spec['masked_sha256'] and sha(root/'private/answers.json')==spec['answers_sha256'] and sha(root/'private/provenance.json')==spec['provenance_sha256']
        table=pq.read_table(root/'masked.parquet');rows=table.to_pylist();per=Counter(r['molecule_id'] for r in rows)
        assert set(per)==set(ans)==set(pro) and not cases&set(per) and len(per)==spec['structures'] and len(rows)==spec['scans'];cases.update(per)
        assert not any(s in table.column_names for s in ('smiles','title','ik14','inchikey','source_id','enamine_catalog_id'))
        for r in rows:
            sig=flexible_print(r)
            assert sig not in scans;scans.add(sig)
        for case,truth in ans.items():
            raw=truth['raw_keys'][0];keyset={raw,truth['key']}
            assert all(identity(s)[0]==truth['key'] for s in truth['smiles']) and not structures&keyset
            assert all(is_confirmation_structure(k)==(folder=='original_full_panel') for k in keyset)
            structures.update(keyset);which[case]=folder
            access=set(pro[case]['accessions']);assert len(access)==per[case] and not access&titles;titles.update(access)
            for r in nominated[raw]:
                if r['title'] not in access:continue
                peaks={round(x,3) for x in r['scan']['ms2_mzs']}
                by[round(float(r['rt'])*100),str(r['energy'])].append((case,round(float(r['mobility']),5),peaks))
        panels[folder]={'cases':len(ans),'distinct_scans':len(rows),'split_sha256':public['split_sha256']}
    allow_file=BASE/'spectre167/adduct/training_keys.txt';allow=set(allow_file.read_text().splitlines());aliases=defaultdict(set)
    for r in pq.read_table(BASE/'spectre163/work/measured.parquet',columns=['key','keys']).to_pylist():
        if r['key'] in allow:
            for raw in r['keys']:
                if within_training_partition(raw,r['key']):aliases[raw].add(r['key'])
    qualified={k.encode() for k,v in aliases.items() if len(v)==1}
    n=0;measured=0;paired=0;flagged=set()
    for line in gzip.open(source):
        n+=1;raw=RAW.search(line)
        if not raw or raw[1] not in qualified:continue
        measured+=1;rt=RT.search(line);ce=CE.search(line)
        if rt is None or ce is None:continue
        candidates=by.get((round(float(rt[1])*100),ce[1].decode()))
        if not candidates:continue
        im=IM.search(line);v=float(im[1]) if im else None
        match=[(case,ms) for case,im0,ms in candidates if v is None or abs(v-im0)<.002]
        if not match:continue
        qs={round(float(x),3) for x in json.loads(line)['mzs']};paired+=len(match)
        flagged.update(case for case,ms in match if len(qs&ms)>=2)
    for folder in panels:panels[folder]['possible_same_July_acquisition_cases']=sum(which[c]==folder for c in flagged)
    result=dict(primary_registration_sha256=sha(lock),method=registered['method'],panels=panels,no_shared_source_accessions=True,no_shared_scan_fingerprints=True,no_shared_structures=True,
        known_reference_manifest_sha256=sha(allow_file),fit_eligible_normalized_reference_identities=len(allow),training_raw_aliases=len(qualified),July_source_rows=n,July_rows_for_training_raw_aliases=measured,
        retention_time_CE_mobility_compatible_pairs=paired,copy_criterion='Same retention time at 0.01 s, same collision energy declaration, mobility within 0.002 when available and at least two product masses at 0.001 Da. Every July filtered record carrying an actual eligible reference structure/alias was screened, including scans outside the later selected adduct, feature and fitting subsets.',
        source_file_sha256=sha(source),verification_code_sha256=sha(Path(__file__)),outcomes_opened=False)
    save(P/'selection_verification.json',result);print('Verified sealed panels, candidate eligible donor rows, possible donor repeats',len(cases),measured,len(flagged),flush=True)

if __name__=='__main__':main()
