"""Resolve a published platform spelling only from a source-confirmed record of the same acquisition."""
import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import sys
import numpy as np

HERE=Path(__file__).resolve().parent
SCALAR_FIELDS=('molecule_id','spectrum_id','adduct','ionization_mode')
VECTOR_FIELDS=('ms2_mzs','ms2_normalized_intensities','collision_energy_ev')
MODEL_NAME='Bruker timsTOF Pro 2'

def digest(data):
    return hashlib.sha256(data).hexdigest()

def record_hash(row):
    # The input IDs prevent a matching scan elsewhere becoming proof of sample identity.
    bio={k:row.get(k) for k in SCALAR_FIELDS}
    bio['precursor_mz']=float(row['precursor_mz'])
    for name in VECTOR_FIELDS:
        bio[name]=[float(v) for v in row[name]]
    return digest(json.dumps(bio,sort_keys=True,separators=(',',':'),allow_nan=False).encode())

def resolve(row,proof):
    original=row.get('instrument_type')
    if not isinstance(original,str) or original.strip().casefold()!='timstof':
        return dict(row),None
    try:
        evidence=proof['records'].get(record_hash(row))
    except (ValueError,TypeError,KeyError):
        return dict(row),None
    if evidence is None or evidence['source_instrument']!=MODEL_NAME:return dict(row),None
    measured=row.get('base_peak_intensity')
    if measured is not None and not np.isclose(float(measured),evidence['base_peak_intensity'],rtol=1e-6,atol=1e-6):
        return dict(row),None
    copied=dict(row)
    copied['instrument_type']=evidence['source_instrument']
    annotation=dict(instrument_as_received=original,source_instrument=evidence['source_instrument'],
                    source_record_sha256=evidence['source_record_sha256'],measurement_sha256=record_hash(row))
    return copied,annotation

def predict(rows,proof):
    from translate import Translator,translate
    native=Translator.load()
    prepared=[];source=[]
    for r in rows:
        wrapped,info=resolve(r,proof)
        if native.supports(wrapped):
            prepared.append(wrapped);source.append(info)
    result=translate(prepared)
    for out,info in zip(result,source,strict=True):
        if info is not None:
            out['instrument_type']=info['instrument_as_received']
            out['source_instrument_evidence']=info
    return result

def create(r174,project):
    from translate171 import program_name
    src=project/'spectre166/external'
    orig=src/'full_peak_audit/matched_original.jsonl.gz'
    mapping={r['spectrum_id']:r['title'] for r in json.loads((src/'full_panel/paired_scans.json').read_text())}
    content={}
    for line in gzip.open(orig,'rb'):
        v=json.loads(line)
        content[v['title']]=(v,digest(line))
    data=[json.loads(s) for s in gzip.open(r174/'inputs/ordinary_wet.jsonl.gz','rt')]
    result={}
    for row in data:
        named,sha=content[mapping[row['spectrum_id']]]
        assert named['instrument']==row['instrument_type']==MODEL_NAME and named['adduct']==row['adduct']
        assert program_name(named['collision_energies'])==program_name(row['collision_energy_ev'])
        assert abs(float(named['pepmass'])-row['precursor_mz'])<1e-10
        m,w=(np.asarray(named[k],float) for k in ('mzs','intensities'))
        ok=np.isfinite(m)&np.isfinite(w)&(w>0);m,w=m[ok],w[ok];idx=np.argsort(m,kind='stable')
        np.testing.assert_allclose(m[idx],row['ms2_mzs'],rtol=0,atol=1e-10)
        np.testing.assert_allclose(w[idx]/np.max(w),row['ms2_normalized_intensities'],rtol=0,atol=1e-12)
        result[record_hash(row)]=dict(source_record_sha256=sha,source_instrument=named['instrument'],
                                      base_peak_intensity=float(w.max()))
    assert len(result)==71
    return dict(records=result,source_table_sha256=digest(orig.read_bytes()),
                map_sha256=digest((src/'full_panel/paired_scans.json').read_bytes()))

def check(r174,proof):
    from translate import Translator,translate
    native=Translator.load()
    rows=[json.loads(s) for s in gzip.open(r174/'inputs/ordinary_wet.jsonl.gz','rt')]
    broad=[{**r,'instrument_type':'timsTOF'} for r in rows]
    assert sum(native.supports(r) for r in broad)==0
    expected=translate(rows);result=predict(broad,proof)
    assert len(expected)==len(result)==71
    for a,b in zip(expected,result,strict=True):
        check=b.copy();extra=check.pop('source_instrument_evidence')
        assert extra['instrument_as_received']=='timsTOF'
        check['instrument_type']=extra['source_instrument'];assert a==check
    assert predict(broad,{'records':{}})==[]
    edited=dict(broad[0],precursor_mz=broad[0]['precursor_mz']+.001)
    assert predict([edited],proof)==[] and predict([dict(broad[0],instrument_type='Orbitrap')],proof)==[]
    assert predict([dict(broad[0],spectrum_id='other')],proof)==[]
    assert predict([dict(broad[0],base_peak_intensity=1)],proof)==[]
    assert predict(rows,proof)==expected
    return dict(scans=len(rows),molecules=len({r['molecule_id'] for r in rows}),source_evidence_rows=len(proof['records']),
        default_native_supported_with_competition_instrument=0,source_bound_supported_with_competition_instrument=len(result),
        points_verified=sum(len(r['ms2_mzs']) for r in result),all_precursors_points_intervals_and_traces_reproduced=True,
        different_spectrum_id_or_mass_rejected=True,contradictory_base_peak_rejected=True,generic_unbound_and_unknown_instrument_excluded=True)

def read_rows(path):
    opener=gzip.open if path.suffix=='.gz' else open
    with opener(path,'rt') as f:return [json.loads(s) for s in f] if '.jsonl' in path.suffixes else json.load(f)

def main():
    p=argparse.ArgumentParser();p.add_argument('r174',type=Path);p.add_argument('mode',choices=('verify','build','predict'))
    p.add_argument('--project',type=Path);p.add_argument('--input',type=Path);p.add_argument('--output',type=Path)
    p.add_argument('--manifest',type=Path,default=HERE/'named_acquisitions.json')
    a=p.parse_args();sys.path[:0]=[str(a.r174.resolve()),str(a.r174.resolve()/'parent')]
    if a.mode=='build':
        if a.project is None:p.error('build needs --project')
        proof=create(a.r174,a.project);a.manifest.write_text(json.dumps(proof,indent=2,sort_keys=True)+'\n')
    else:proof=json.loads(a.manifest.read_text())
    if a.mode=='predict':
        if a.input is None or a.output is None:p.error('predict needs --input and --output')
        a.output.write_text(json.dumps(predict(read_rows(a.input),proof),allow_nan=False)+'\n')
    else:
        result=check(a.r174,proof)
        if a.mode=='build':(HERE/'contract_checks.json').write_text(json.dumps(result,indent=2)+'\n')
        print(json.dumps(result))

if __name__=='__main__':main()
