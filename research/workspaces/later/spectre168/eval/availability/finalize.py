"""Bind both held-out source panels, keeping their strata, masks, and answers distinct."""
import csv
import gzip
import hashlib
import json
import os
from collections import Counter
from pathlib import Path

import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq
from rdkit import RDLogger

import prepare_panels as pp
from common162 import read,save,sha
from map_filtered import normalized
from panel155 import flexible_print
from partition import is_confirmation_structure

HERE=Path(__file__).resolve().parent
BASE=HERE.parents[2]
STRICT=HERE/'strict'
AUDITS=('reannotation.json','scan_audit.json','other_exposure.json','offers.json',
        'strict/identity_audit.json','strict/offers.json','strict/coarse_decoys.json',
        'strict/public_full.json','strict/july_audit.json','strict/may_audit.json','strict/r168_fit_exposure.json','strict/r168_extra_exposure.json')

def token(key,salt):
    return hashlib.sha256((salt+':'+key).encode()).digest()

def exposures(staged):
    target={alias:raw for raw,rs in staged.items() for alias in (raw,rs[0]['norm'])}
    found=set();hist=[];masks=[];spectrum_signatures=set()
    for path in sorted(BASE.glob('spectre*/**/answers.json')):
        if path.parts[len(BASE.parts)]=='spectre168':continue
        d=read(path)
        if not isinstance(d,dict):continue
        for row in d.values():
            if not isinstance(row,dict) or 'key' not in row:continue
            found.update(target[k] for k in (row['key'],*row.get('raw_keys',())) if k in target)
        hist.append(sha(path))
        root=path.parent.parent if path.parent.name in ('private','evaluation') else path.parent
        f=root/'masked.parquet'
        if f.is_file() and sha(f) not in masks:
            masks.append(sha(f))
            for r in pq.read_table(f).to_pylist():
                q=pp.clean(r)
                if q:spectrum_signatures.add(flexible_print(q))
    keyfiles={}
    for root in (BASE/'spectre165',BASE/'spectre166',BASE/'spectre167',BASE/'spectre168'):
        for p in sorted(set(root.rglob('*training_keys.txt'))|set(root.rglob('*candidate_keys.txt'))):
            if HERE in p.parents:continue
            keys=set(p.read_text().splitlines())
            found.update(target[k] for k in keys if k in target)
            keyfiles[str(p.relative_to(BASE))]=sha(p)
    return found,spectrum_signatures,dict(known_history_manifests=len(hist),distinct_masks=len(masks),
        historical_acquisition_fingerprints=len(spectrum_signatures),training_or_calibration_keys_sha256=keyfiles)

def main():
    RDLogger.DisableLog('rdApp.*')
    protocol=read(HERE/'protocol.json');salt=protocol['salt'];pp.SALT=salt
    audits={n:read(HERE/n) for n in AUDITS}
    with gzip.open(STRICT/'staged.json.gz') as f:staged=json.load(f)
    hashes={n:sha(HERE/n) for n in AUDITS}
    rejected=set()
    for d in audits.values():rejected.update(d.get('excluded',{}))
    earlier,previous_scans,exposure=exposures(staged)
    rejected.update(earlier)
    allfull={r['title']:r for l in gzip.open(STRICT/'july_full.jsonl.gz') for r in [json.loads(l)]}
    ordered=sorted(staged,key=lambda k:token(k,salt))
    clean={'complementary':[],'original':[]};used_keys=set();used_scans=set(previous_scans)
    for k in ordered:
        if k in rejected:continue
        rs=staged[k];n=rs[0]['norm']
        stratum='original' if is_confirmation_structure(k) else 'complementary'
        if is_confirmation_structure(k)!=is_confirmation_structure(n):raise ValueError('Mixed stratum')
        if {k,n}&used_keys:continue
        chosen=pp.choose([r['scan'] for r in rs], k)
        titles=[]
        for q in chosen:
            exact=[r['title'] for r in rs if q==r['scan']]
            if len(exact)!=1:break
            titles.append(exact[0])
        if not chosen or len(set(titles))!=len(chosen):continue
        scans=[normalized(allfull[t]) for t in titles]
        fingerprints={flexible_print(q) for q in scans}
        if fingerprints&used_scans:continue
        used_scans|=fingerprints;used_keys.update((k,n));clean[stratum].append((k,rs,titles,scans))
    scanmeta=audits['strict/july_audit.json']
    may=audits['strict/may_audit.json']
    counts={k:len(v) for k,v in clean.items()}
    for stratum,folder,prefix,cap in [('complementary','full_panel','AS',48),('original','original_full_panel','AT',9)]:
        if stratum=='complementary' and counts[stratum]<24:raise ValueError(f'External primary has only {counts[stratum]} fully eligible candidates')
        if not clean[stratum]:continue
        dest=HERE/folder;tmp=HERE/(folder+'_tmp')
        if dest.exists() or tmp.exists():raise FileExistsError(dest)
        tmp.mkdir(mode=0o700);private=tmp/'private';private.mkdir(mode=0o700)
        gold={};source={};prov={};rows=[]
        for k,rs,titles,qs in clean[stratum][:cap]:
            c=f'{prefix}{len(gold)+1:03d}'
            gold[c]=dict(key=rs[0]['norm'],raw_keys=[k],smiles=sorted({r['smiles'] for r in rs}))
            prov[c]=dict(accessions=titles,structure_selection_digest=token(k,salt).hex())
            source[c]='July Enveda-180 full-peak commercial standards on Bruker timsTOF'
            rows.extend(dict(q,molecule_id=c,spectrum_id=f'{c}-{j}') for j,q in enumerate(qs,1))
        save(private/'answers.json',gold);save(private/'provenance.json',prov);os.chmod(private/'answers.json',0o600);os.chmod(private/'provenance.json',0o600)
        pq.write_table(pa.Table.from_pylist(rows),tmp/'masked.parquet',compression='zstd');save(tmp/'sources.json',source)
        s=dict(stratum=stratum,meaning=protocol['selection'] if stratum=='complementary' else 'Original R141 reserve, separate supplementary confirmation. No combined primary statistic.',
             structures=len(gold),selected=len(gold),scans=len(rows),qualifying_before_registered_cap=counts[stratum],primary=(stratum=='complementary'),masked_sha256=sha(tmp/'masked.parquet'),answers_sha256=sha(private/'answers.json'),provenance_sha256=sha(private/'provenance.json'),private_answers='private/answers.json',private_provenance='private/provenance.json',
             source='https://zenodo.org/records/21346580',prior_source='https://zenodo.org/records/20436851',
             source_file_sha256=scanmeta['release']['sha256'],may_source_sha256=may['release']['sha256'],
             policy_sha256=sha(HERE/'protocol.json'),selection_protocol_sha256=sha(HERE/'protocol.json'),
             structure_selection_salt=salt,reachable_population_census=read(HERE/'stage.json'),final_source_and_overlap_checks=hashes,
             peak_count_median=float(np.median([len(q['ms2_mzs']) for q in rows])),acquisition_adduct_counts=dict(Counter(q['adduct'] for q in rows)),
             known_scope=protocol['limits'],explicit_previous_exposure_audits=exposure,outcomes_opened=False)
        save(tmp/'split.json',s);tmp.rename(dest)
        print('Sealed',stratum,len(gold),len(rows),s['masked_sha256'],sha(dest/'split.json'),flush=True)
    receipt=dict(panels={},primary='complementary',primary_and_supplement_pooled=False,full_source_checks={'july':scanmeta['release'],'may':may['release']},
        filtered_scan_checks=audits['scan_audit.json']['counts'],full_scan_checks=audits['strict/public_full.json']['historic_reference_rows_at_compatible_mass'],
        full_source_identity_checks=audits['strict/identity_audit.json']['datasets'],prior_explicit_candidate_registry=audits['strict/offers.json']['materialized'],
        prior_coarse_cids=audits['strict/coarse_decoys.json']['historical_unique_cids'],extra_exposure=exposure,
        detailed_r168_fit_check={k:v for k,v in audits['strict/r168_fit_exposure.json'].items() if k!='excluded'},
        detailed_extra_fit_check={k:v for k,v in audits['strict/r168_extra_exposure.json'].items() if k!='excluded'},
        stage_sha256=sha(HERE/'audit_universe.json'),selection_protocol_sha256=sha(HERE/'protocol.json'),method_code_sha256={n:sha(HERE/n) for n in ('assemble_audit.py','prepare.py','finalize.py','precursors.py','fit_exposure.py')})
    for folder in ('full_panel','original_full_panel'):
        key=HERE/folder/'split.json'
        if key.exists():
            s=read(key);receipt['panels'][s['stratum']]={n:s[n] for n in ('structures','scans','qualifying_before_registered_cap','masked_sha256','peak_count_median','acquisition_adduct_counts')}
            receipt['panels'][s['stratum']]['split_sha256']=sha(key)
    save(HERE/'source_receipt.json',receipt)
if __name__=='__main__':main()
