"""Source and cohort contract counts on already-public files; quantitative replay of the acquisition-type comparator."""
import argparse
import gzip
import json
import sys
from collections import Counter
from pathlib import Path
import numpy as np
import pandas as pd
from energy import HERE,write

def main():
    p=argparse.ArgumentParser();p.add_argument('project',type=Path);p.add_argument('r174',type=Path)
    a=p.parse_args();sys.path[:0]=[str(a.r174.resolve()),str(a.r174.resolve()/'parent')]
    import pyarrow.parquet as pq
    full=a.project/'spectre148/source/train.parquet'
    cohorts={}
    for lab in ('enveda-180','enveda-np-examples'):
        d=pq.read_table(full,filters=[('ingest_lib','=',lab)],
            columns=['base_peak_intensity','adduct','instrument_type','collision_energy_orig_units']).to_pandas()
        hi=d.base_peak_intensity.dropna()
        cohorts[lab]=dict(rows=len(d),non_null_apex=len(hi),raw_apex_percentiles=hi.quantile([0,.10,.5,.90,1]).tolist(),
            instrument_values=d.instrument_type.value_counts().to_dict(),energy_units=d.collision_energy_orig_units.value_counts().to_dict(),
            single_positive_water_loss=int((d.adduct=='[M-H2O+H]+').sum()))
    masks={};train_cols=pq.ParquetFile(full).schema_arrow.names
    for name,folder in [('AP','spectre166/panel'),('AQ','spectre166/external/full_panel')]:
        df=pq.read_table(a.project/folder/'masked.parquet').to_pandas()
        masks[name]=dict(columns=df.columns.tolist(),molecules=df.molecule_id.nunique(),rows=len(df),
            instruments=dict(df.instrument_type.value_counts()),wet_scans=int((df.adduct=='[M-H2O+H]+').sum()))
        masks[name]['instruments']={k:int(v) for k,v in masks[name]['instruments'].items()}
    official_description={'source_url':'https://www.kaggle.com/code/evgendvorkin/enveda-casmi-2026/input?scriptVersionId=350922451',
        'n_test_columns':12,'comparison_to_masks':['base_peak_intensity','collision_energy_orig','collision_energy_orig_units'],
        'no_explicit_test_field':['retention_time','collision_cross_section','precursor_MS1_envelope','candidate_structure'],
        'instrument_family':'timsTOF','entry_and_merger_utc':'2026-12-07T23:59:00Z','final_submission_utc':'2026-12-14T23:59:00Z',
        'timeline_url':'https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/'}
    write('input_audit.json',dict(official_training=cohorts,official_training_columns=train_cols,development_masks=masks,
                                 documented_test=official_description))
    from energy_predict import predict
    exposed=json.load(gzip.open(HERE/'public_np_pairs.json.gz'))
    rows=[dict(x['wet'],molecule_id=x['key'],spectrum_id=f"NPW{x['scan']:02}") for x in exposed]
    vals={};fixtures=rows+[dict(rows[0],instrument_type='Orbitrap'),
                            dict(rows[0],adduct='[M+H]+'),dict(rows[0],collision_energy_ev=[80.])]
    for method in ('acquisition_type','interpolation'):
        pred=predict(fixtures,a.r174,method)
        assert {tuple(x['measured_collision_energy_ev']) for x in pred}=={(35.,),(20.,50.)}
        assert len(pred)==22
        vals[method]=dict(outputs=len(pred),newly_supported_program_groups=2)
    c=pd.read_csv(HERE/'step_comparator_cells.csv.gz');f=pd.read_csv(HERE/'np_energy_cells.csv.gz')
    total=pd.concat([c[c.arm=='acquisition_type_control'],f[f.arm=='fixed40']]).groupby(['key','arm']).mean(numeric_only=True)
    diff=total.xs('acquisition_type_control',level='arm')-total.xs('fixed40',level='arm')
    ci={}
    for name in ['strong_shortfall','nsse','false_intensity','cosine']:
        x=diff[name].dropna().to_numpy();idx=np.random.default_rng(175).integers(len(x),size=(6000,len(x)))
        ci[name]=dict(donors=len(x),delta=float(x.mean()),ci95=np.quantile(x[idx].mean(1),[.025,.975]).tolist())
    write('deployment_check.json',dict(research_inference=vals,unsupported_instrument_and_energy_filtered=True,
                                     acquisition_type_minus_fixed40=ci))

if __name__=='__main__':main()
