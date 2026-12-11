"""Trace the provenance of positive single-water producer acquisitions using approved R168 keys."""
import argparse,collections,csv,gzip,hashlib,json,re
from pathlib import Path
import numpy as np
import pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq

HERE=Path(__file__).resolve().parent
WET='[M-H2O+H]+'
DRY='[M+H]+'
RAW_KEY=re.compile(rb'"inchikey":"([A-Z]{14})-')
ENERGY=re.compile(r'\d+(?:\.\d+)?')

def energy(x):
    vals=x if isinstance(x,list) else ENERGY.findall(str(x))
    return '|'.join(format(float(v),'.6g') for v in vals)
def sha(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def native_ok(r):
    if r['charge']!='1+':return False
    mz=np.asarray(r['mzs'],float);y=np.asarray(r['intensities'],float);p=float(r['pepmass'])
    # Exact censoring and normalization used by the historical measured bank.
    ok=np.isfinite(mz)&np.isfinite(y)&(y>0)&(mz>10)&(mz<p-1.51)
    return np.count_nonzero(ok)>=2
def slim(r,official=False,i=None):
    if official:
        return dict(key=r['inchikey14'],full=r['inchikey'],ce=energy(r['collision_energy_ev']),ad=r['adduct'],orig=r['adduct_orig'],
          p=float(r['precursor_mz']),m=np.asarray(r['ms2_mzs'],float),w=np.asarray(r['ms2_normalized_intensities'],float),
          src=str(i),ins=r['instrument_type'])
    return dict(key=r['inchikey'][:14],full=r['inchikey'],ce=energy(r['collision_energies']),ad=r['adduct'],orig=r['adduct'],
                p=float(r['pepmass']),m=np.asarray(r['mzs'],float),w=np.asarray(r['intensities'],float),
                src=r['title'],ins=r.get('instrument'))
def producer(path,allowed,only_wet=False):
    rows=[]
    with gzip.open(path,'rb') as f:
        for ln in f:
            if only_wet and b'"adduct":"[M-H2O+H]+"' not in ln:continue
            hit=RAW_KEY.search(ln)
            if not hit or hit[1].decode() not in allowed:continue
            r=json.loads(ln)
            if r.get('charge')!='1+' or (only_wet and not native_ok(r)):continue
            rows.append(slim(r))
    return rows
def official(path,allowed):
    pf=pq.ParquetFile(path)
    fields=['ingest_lib','inchikey','inchikey14','ionization_mode','adduct','adduct_orig','precursor_mz','collision_energy_ev','instrument_type','ms2_mzs','ms2_normalized_intensities']
    rows=[]; summary=collections.Counter(); orig=collections.Counter();lookup=pa.array(sorted(allowed));idx=0
    for j in range(pf.num_row_groups):
        st=pf.metadata.row_group(j).column(0).statistics
        if st and not st.min<='enveda-180'<=st.max:continue
        for b in pf.iter_batches(row_groups=[j],columns=fields,batch_size=2048):
            src=pa.Table.from_batches([b])
            src=src.filter(pc.and_(pc.equal(src['ingest_lib'],'enveda-180'),pc.is_in(src['inchikey14'],value_set=lookup)))
            for r in src.to_pylist():
                summary[str(r['adduct'])]+=1;orig[str(r['adduct_orig'])]+=1
                if str(r['ionization_mode']).lower()=='positive':rows.append(slim(r,True,idx))
                idx+=1
    return rows, dict(summary),dict(orig)
def fingerprint(left,right):
    m=left['m'];w=left['w'];o=right['m'];v=right['w'];bound=min(left['p'],right['p'])-1.51
    sel=np.flatnonzero(np.isfinite(m)&np.isfinite(w)&(m>10)&(m<bound)&(w>0))
    sel=sel[np.argsort(-w[sel],kind='stable')[:12]]
    ok=np.isfinite(o)&np.isfinite(v)&(o>10)&(o<bound)&(v>0)
    o=o[ok];v=v[ok];links=[];used=set()
    for i in sel:
        tol=max(.0015,5e-6*m[i]);c=np.flatnonzero(abs(o-m[i])<=tol)
        avail=[t for t in c if t not in used]
        if avail:
            t=min(avail,key=lambda j:(abs(o[j]-m[i]),-v[j]))
            links.append((w[i],v[t]));used.add(t)
    if not links:return dict(n=0,coverage=0.,cosine=0.,ratio_agree=0,match=False)
    a,b=np.array(links).T;coverage=float(a.sum()/w[sel].sum());cos=float(a@b/(np.linalg.norm(a)*np.linalg.norm(b)))
    ratio=b/a;n_agree=int(np.count_nonzero(abs(ratio/np.median(ratio)-1)<=.02))
    return dict(n=len(a),coverage=coverage,cosine=cos,ratio_agree=n_agree,
      match=bool(len(a)>=4 and coverage>=.90 and cos>=.995 and n_agree>=4))
def grade(queries,rows):
    by=collections.defaultdict(list);bykey=collections.Counter();pool=collections.defaultdict(list)
    for a in rows:
        by[a['key'],a['ce']].append(a);bykey[a['key']]+=1;pool[a['ce']].append(a)
    pool={k:sorted(v,key=lambda r:r['p']) for k,v in pool.items()};masses={k:np.array([r['p'] for r in v]) for k,v in pool.items()}
    results=[]
    for a in queries:
        q=a['p'];group=by[a['key'],a['ce']];cand=[]
        for b in group:
            near=abs(q-b['p'])<=max(.002,q*10e-6)
            m=fingerprint(a,b)
            cand.append(dict(id=b['src'],ad=b['ad'],orig=b['orig'],full=(b['full']==a['full']),dp=b['p']-q,near=bool(near),**m))
        near=[r for r in cand if r['near']]
        far=[r for r in cand if not r['near'] and r['match']]
        nearest=None
        if a['ce'] in masses:
            arr=pool[a['ce']];pv=masses[a['ce']];i=pv.searchsorted(q);l,r=i-1,i
            while l>=0 or r<len(pv):
                if r>=len(pv) or (l>=0 and q-pv[l]<=pv[r]-q):other=arr[l];l-=1
                else:other=arr[r];r+=1
                if other['key']!=a['key']:
                    nearest=fingerprint(a,other);break
        results.append(dict(source_id=a['src'],key=a['key'],ce=a['ce'],ad=a['ad'],prec=q,n_key=bykey[a['key']],n_group=len(cand),
         near=near,far=far,best=max([x['coverage'] for x in cand],default=0.),decoy_match=nearest and nearest['match']))
    return results
def report(rs):
    ads=collections.Counter((c['ad'],c['orig']) for r in rs for c in r['near'])
    return dict(scans=len(rs),keys=len({r['key'] for r in rs}),any_molecule=sum(bool(r['n_key']) for r in rs),
        same_molecule_program=sum(bool(r['n_group']) for r in rs),near=sum(bool(r['near']) for r in rs),
        unique_near=sum(len(r['near'])==1 for r in rs),near_fullkey=sum(any(v['full'] for v in r['near']) for r in rs),
        near_spectral=sum(any(v['match'] for v in r['near']) for r in rs),
        unique_near_fullkey_spectral=sum(len(r['near'])==1 and r['near'][0]['full'] and r['near'][0]['match'] for r in rs),
        near_spectral_but_different_adduct=sum(any(c['match'] and c['ad']!=r['ad'] for c in r['near']) for r in rs),
        same_peaks_other_precursor=sum(bool(r['far']) for r in rs),decoy_spectral=sum(r['decoy_match'] is True for r in rs),
        near_adducts={str(k):int(v) for k,v in ads.items()})
def main():
    arg=argparse.ArgumentParser();arg.add_argument('project',type=Path);arg.add_argument('may',type=Path);arg.add_argument('july',type=Path);a=arg.parse_args()
    approved_file=a.project/'spectre168/wide/bank.npz'
    allowed=set(np.load(approved_file)['keys'].tolist())
    wet=producer(a.july,allowed,True);keys={r['key'] for r in wet};wet_pairs={(r['key'],r['ce']) for r in wet}
    july_all=producer(a.july,keys);may=producer(a.may,keys);train,ads,orig=official(a.project/'spectre148/source/train.parquet',keys)
    dry=[r for r in july_all if r['ad']==DRY and (r['key'],r['ce']) in wet_pairs]
    may_wet=[r for r in may if r['ad']==WET]
    arms={k:grade(queries,cand) for k,queries,cand in [('July_wet_to_official',wet,train),('July_intact_to_official',dry,train),('July_wet_to_May',wet,may),('July_intact_to_May',dry,may),('May_wet_to_official',may_wet,train)]}
    out={k:report(v) for k,v in arms.items()}
    out.update(approved_keys=len(allowed),producer_water_keys=len(keys),official_normalized_adducts_wet_donors=ads,official_original_adducts_wet_donors=orig,
       source_sha256=dict(bank=sha(approved_file),may=sha(a.may),july=sha(a.july)),protocol_sha256=sha(HERE/'protocol.md'))
    with gzip.GzipFile(str(HERE/'comparison_rows.json.gz'),'wb',mtime=0) as f:f.write(json.dumps(arms,separators=(',',':')).encode())
    (HERE/'result.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,indent=2),flush=True)
if __name__=='__main__':main()
