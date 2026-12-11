"""Research-only prediction for the two unsupported energy settings actually evaluated on known NP examples."""
import argparse
import gzip
import json
import sys
from pathlib import Path
import numpy as np
from threadpoolctl import threadpool_limits
from energy import H2O,weights,point

def predict(rows,r174,method):
    from translate171 import Translator,safe_peaks,instrument_name
    model=Translator.load(r174/'parent/model.joblib')
    result=[]
    for r in rows:
        if r.get('adduct')!='[M-H2O+H]+' or str(r.get('ionization_mode','')).lower()!='positive':continue
        instrument=instrument_name(r.get('instrument_type'))
        if instrument not in {'BRUKER TIMSTOF PRO 2','TIMSTOF'}:continue
        ev=tuple(float(v) for v in r.get('collision_energy_ev',[]))
        if ev not in {(35.,),(20.,50.)}:continue
        precursor=r['precursor_mz']
        m,h=safe_peaks(r['ms2_mzs'],r['ms2_normalized_intensities'],precursor)
        if len(m)<2:continue
        if method=='acquisition_type':
            proxy='40' if len(ev)==1 else '20|40|60';model_weights={proxy:1.}
            pm,ph=model.translation(m,h,precursor,proxy,'learned')
        else:
            (pm,ph),_=point(model,r,safe_peaks);model_weights=weights(ev)
        result.append(dict(spectrum_id=r.get('spectrum_id'),molecule_id=r.get('molecule_id'),
             measured_wet_adduct=r['adduct'],predicted_intact_adduct='[M+H]+',
             measured_instrument=r['instrument_type'],measured_collision_energy_ev=list(ev),
             training_instrument='Bruker timsTOF Pro 2',model_energy_weights=model_weights,
             instrument_applicability=('model_name_reported' if instrument=='BRUKER TIMSTOF PRO 2'
                                       else 'family_only_exact_model_unverified'),
             spectrum_origin='exploratory_predicted_intact',method=method,
             predicted_precursor_mz=precursor+H2O,predicted_mzs=pm.tolist(),
             predicted_relative_heights=ph.tolist()))
    return result

def main():
    p=argparse.ArgumentParser();p.add_argument('r174',type=Path);p.add_argument('input',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--method',choices=('acquisition_type','interpolation'),default='acquisition_type')
    a=p.parse_args();sys.path[:0]=[str(a.r174.resolve()),str(a.r174.resolve()/'parent')]
    op=gzip.open if a.input.suffix=='.gz' else open
    with op(a.input,'rt') as f:rows=[json.loads(s) for s in f] if '.jsonl' in a.input.suffixes else json.load(f)
    a.output.write_text(json.dumps(predict(rows,a.r174,a.method),allow_nan=False)+'\n')

if __name__=='__main__':
    with threadpool_limits(1):main()
