"""Check whether a source spectrum moved to a different approved identity or precursor."""
import argparse,bisect,collections,gzip,json
from pathlib import Path
import numpy as np
import pyarrow as pa,pyarrow.compute as pc,pyarrow.parquet as pq
from audit import WET,DRY,ENERGY,RAW_KEY,energy,fingerprint,producer,slim,sha,HERE

def run(project,may,july):
    z=np.load(project/'spectre168/wide/bank.npz');allowed=set(z['keys'])
    wet=producer(july,allowed,True)
    bank_indices=np.flatnonzero(z['ad']==7);assert len(bank_indices)==len(wet)==773
    signatures=collections.Counter((z['keys'][z['group'][i]],round(float(z['prec'][i]),2),round(float(z['energy'][i]),2)) for i in bank_indices)
    # Compare with float32 rounding, exactly as in the preserved bank.
    source_signatures=collections.Counter((r['key'],round(float(np.float32(r['p'])),2),round(np.mean([float(i) for i in r['ce'].split('|')]),2)) for r in wet)
    assert source_signatures==signatures
    by=collections.defaultdict(list)
    for r in wet:by[r['ce']].append(r)
    for k in by:by[k].sort(key=lambda r:r['p'])
    masses={k:np.array([a['p'] for a in v]) for k,v in by.items()}
    raw_rows={};checks=collections.Counter();all_hits=collections.defaultdict(list);hit_q=collections.defaultdict(set)
    def inspect(lib,r):
        if r['ce'] not in by:return
        pp=r['p'];tol=max(.0021,abs(pp)*.0000101)
        idx=masses[r['ce']]
        for a in by[r['ce']][idx.searchsorted(pp-tol):idx.searchsorted(pp+tol,'right')]:
            if a['key']==r['key'] or abs(a['p']-pp)>max(.002,1e-5*a['p']):continue
            stats=fingerprint(a,r)
            checks[(lib,'candidate_pairs')]+=1;hit_q[lib].add(a['src'])
            if not stats['match']:continue
            tight=stats['ratio_agree']>=8 and stats['cosine']>=.999
            all_hits[lib].append(dict(wet=a['src'],wet_key=a['key'],reference=r['src'],key=r['key'],adduct=r['ad'],ce=r['ce'],
                                     ppm=float(1.e6*(pp-a['p'])/a['p']),tight=tight,**stats))
    files={};targets={'enveda_010958_07','enveda_013572_06','enveda_010960_07','enveda_013470_05'}
    keys_of_interest={'BLDQCFKCRWILHR','BUEFGGMXCPHJAU'}
    for name,path in [('May',may),('July',july)]:
        with gzip.open(path,'rb') as f:
            for line in f:
                hit=RAW_KEY.search(line)
                if hit is None:continue
                k=hit[1].decode()
                if k not in allowed or (name=='July' and k not in keys_of_interest):continue
                o=json.loads(line)
                if o['charge']!='1+':continue
                ce=energy(o['collision_energies']);pp=float(o['pepmass'])
                if k in keys_of_interest and ce=='20|40|60' and o['adduct'] in [DRY,WET]:
                    files[name+'_'+o['title']]={v:o.get(v) for v in ('inchikey','adduct','pepmass','precursor_intensity','rtinseconds','precursor_im','title','collision_energies')}
                if name=='May':inspect(name,slim(o))
    f=pq.ParquetFile(project/'spectre148/source/train.parquet');keys=pa.array(sorted(allowed))
    cols=['ingest_lib','inchikey','inchikey14','ionization_mode','adduct','adduct_orig','precursor_mz','collision_energy_ev','instrument_type','ms2_mzs','ms2_normalized_intensities']
    i=0
    for j in range(f.num_row_groups):
        st=f.metadata.row_group(j).column(0).statistics
        if st and not st.min<='enveda-180'<=st.max:continue
        for batch in f.iter_batches(row_groups=[j],columns=cols,batch_size=2048):
            tab=pa.Table.from_batches([batch]);tab=tab.filter(pc.and_(pc.equal(tab['ingest_lib'],'enveda-180'),pc.and_(pc.equal(tab['ionization_mode'],'positive'),pc.is_in(tab['inchikey14'],value_set=keys))))
            for r in tab.to_pylist():
                ce=energy(r['collision_energy_ev']);pp=float(r['precursor_mz']);tol=max(.0021,pp*.0000101)
                if ce in by and masses[ce].searchsorted(pp-tol)<masses[ce].searchsorted(pp+tol,'right'):
                    inspect('official',slim(r,True,i))
                i+=1
    result={lib:dict(possible_pairs=checks[lib,'candidate_pairs'],wet_scans_with_any_compatible_other_key=len(hit_q[lib]),
                        spectral_pairs=len(all_hits[lib]),wet_scans_with_spectral_pair=len({a['wet'] for a in all_hits[lib]}),
                        high_specificity_pairs=sum(r['tight'] for r in all_hits[lib]),hits=all_hits[lib]) for lib in ['May','official']}
    result['bank_positive_wet_recovery_verified']=True;result['physical_metadata_for_two_same_key_different_precursor_hits']=files
    result['hashes']=dict(protocol=sha(HERE/'alias_protocol.md'),source_code=sha(__file__))
    (HERE/'cross_key.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    for lib in ('May','official'):print(lib,{k:v for k,v in result[lib].items() if k!='hits'})
    print(json.dumps(files))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('project',type=Path);p.add_argument('may',type=Path);p.add_argument('july',type=Path);args=p.parse_args();run(args.project,args.may,args.july)
