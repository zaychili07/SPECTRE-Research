import gzip,json
from pathlib import Path
from collections import defaultdict,Counter
import numpy as np
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
from profile_features import shape,signature

root=Path(__file__).resolve().parent
original=Path('/workspace/scratch/55dc287f2409')
fn=original/'spectre148/source/train.parquet'
z=np.load(original/'spectre168/wide/bank.npz')
allowed=pa.array(z['keys'].tolist())
columns=['ingest_lib','inchikey14','normalized_smiles','precursor_mz','adduct','instrument_type','collision_energy_ev','ms2_mzs','ms2_normalized_intensities']
source=pq.ParquetFile(fn);groups=[];hits=Counter();samples=defaultdict(list);smiles={}
for ix in range(source.num_row_groups):
    st=source.metadata.row_group(ix).column(0).statistics
    if st is None or st.min<='enveda-180'<=st.max:groups.append(ix)
for block in source.iter_batches(batch_size=2048,columns=columns,row_groups=groups):
    b=pa.Table.from_batches([block]);take=pc.and_(pc.equal(b['ingest_lib'],'enveda-180'),pc.is_in(b['inchikey14'],value_set=allowed))
    for r in b.filter(take).to_pylist():
        sig=signature(r)
        if not sig:continue
        y=shape(r)
        if y is None:continue
        k=r['inchikey14'];smiles[k]=r['normalized_smiles'];samples[k,sig].append(y);hits[sig]+=1
training=[(k,s,np.median(y,axis=0).tolist()) for (k,s),y in sorted(samples.items())]
with gzip.GzipFile(str(root/'training_profile.json.gz'),'wb',mtime=0) as f:
    f.write(json.dumps({'training':training,'smiles':smiles,'scope':'official enveda-180 intersect frozen R168 reference keys','raw_counts':dict(hits)},separators=(',',':')).encode())
print(len(smiles),len(training),hits,flush=True)
