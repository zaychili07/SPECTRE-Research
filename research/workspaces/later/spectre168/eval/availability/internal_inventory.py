"""Estimate unused public reserve size without exposing outcomes or claiming external independence."""
from pathlib import Path
import pyarrow as pa,pyarrow.compute as pc,pyarrow.parquet as pq
from common162 import save,sha
from partition import is_confirmation_structure
import competition,stage
P=Path(__file__).resolve().parent;BASE=P.parents[2]
def main():
    stage.ROOT=P;deny,*_=stage.hist()
    for r in ('spectre166','spectre167','spectre168'):
        for f in [*(BASE/r).glob('**/*training_keys.txt'),*(BASE/r).glob('**/*candidate_keys.txt')]:
            if P not in f.parents:deny.update(f.read_text().splitlines())
    source=BASE/'spectre148/source/train.parquet';tab=pq.ParquetFile(source);allk=set();good=set();count=0
    ads=pa.array(list(competition.ADDUCTS))
    for i in range(tab.num_row_groups):
        z=tab.read_row_group(i,columns=['ingest_lib'])
        if not pc.any(pc.equal(z['ingest_lib'],'enveda-180')).as_py():continue
        for batch in tab.iter_batches(row_groups=[i],columns=['ingest_lib','inchikey14','adduct','ionization_mode']):
            b=batch.filter(pc.equal(batch['ingest_lib'],'enveda-180'));count+=len(b)
            b=b.filter(pc.is_in(b['adduct'],value_set=ads))
            d=b.to_pydict()
            for k,a,p in zip(d['inchikey14'],d['adduct'],d['ionization_mode']):
                if not k or competition.polarity({'ionization_mode':p})!=competition.ADDUCTS[a][1]:continue
                allk.add(k)
                if k not in deny and is_confirmation_structure(k):good.add(k)
    save(P/'public_reserve.json',dict(source_rows=count,ordinary_raw_keys=len(allk),raw_reserved_after_known_identity_filters=len(good),raw_deny_scope=len(deny),previously_accessible_public_training_file_sha256=sha(source),role='Potential internal check only. Its raw spectra are in the Kaggle training file, even where the SPECTRE resolver withheld identities from supervised fits. Counts precede final normalized chemistry, donor-copy and candidate checks. No new public cohort graded.'))
    print('Public source rows and preliminary internal reserve',count,len(good),flush=True)
if __name__=='__main__':main()
