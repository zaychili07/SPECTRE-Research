"""Report adduct coverage of known ordinary spectra without using ranks or labels."""
from collections import Counter,defaultdict
from pathlib import Path
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
from common162 import save,sha
import competition

P=Path(__file__).resolve().parent
BASE=P.parents[2]
WATER={'[M-H2O+H]+','[M-2H2O+H]+','[M-H2O-H]-'}
INTACT={'[M+H]+','[M-H]-'}

def summary(by):
    return dict(molecules=len(by),any_water_loss=sum(bool(x&WATER) for x in by.values()),only_water_loss=sum(bool(x) and x<=WATER for x in by.values()),
                any_intact_protonated_or_deprotonated=sum(bool(x&INTACT) for x in by.values()))

def main():
    panels={}
    for tag,path in {'AP':BASE/'spectre166/panel/masked.parquet','AQ':BASE/'spectre166/external/full_panel/masked.parquet',
        'AR':BASE/'spectre167/next_holdout/full_panel/masked.parquet','AS':P/'full_panel/masked.parquet','AT':P/'original_full_panel/masked.parquet'}.items():
        groups=defaultdict(set)
        for row in pq.read_table(path,columns=['molecule_id','adduct']).to_pylist():groups[row['molecule_id']].add(row['adduct'])
        panels[tag]=dict(summary(groups),mask_sha256=sha(path))
    source=BASE/'spectre148/source/train.parquet';table=pq.ParquetFile(source);ads=pa.array(list(competition.ADDUCTS));public=defaultdict(set);raw_adducts=Counter()
    for i in range(table.num_row_groups):
        labels=table.read_row_group(i,columns=['ingest_lib'])
        if not pc.any(pc.equal(labels['ingest_lib'],'enveda-180')).as_py():continue
        for chunk in table.iter_batches(row_groups=[i],columns=['ingest_lib','inchikey14','adduct','ionization_mode']):
            source_chunk=chunk.filter(pc.equal(chunk['ingest_lib'],'enveda-180'))
            raw_adducts.update({item['values']:item['counts'] for item in source_chunk['adduct'].value_counts().to_pylist()})
            batch=source_chunk.filter(pc.is_in(source_chunk['adduct'],value_set=ads))
            for key,ad,mode in zip(*(batch[c].to_pylist() for c in ('inchikey14','adduct','ionization_mode'))):
                if key and mode==competition.ADDUCTS[ad][1]:public[key].add(ad)
    doc=dict(panels=panels,competition_distributed_training=dict(summary(public),source_sha256=sha(source),total_raw_Enveda_rows=sum(raw_adducts.values()),all_raw_adduct_row_counts=dict(raw_adducts)),
        scope='All valid ordinary Enveda adducts in public competition training are grouped by raw connectivity with any number of scans. The five validation panels use their own masked grouping and cap on scans. Hidden competition adduct distribution is unknown. No labels or performance used.')
    save(P/'source_mix.json',doc);print({k:v['any_water_loss'] for k,v in panels.items()},summary(public),flush=True)

if __name__=='__main__':main()
