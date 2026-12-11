"""Check prior-consensus, individual-acquisition and peak-profile reuse on allowed records only."""
from collections import Counter,defaultdict
from itertools import combinations
from bisect import bisect_left,bisect_right
import argparse,re
from select_cohort import *
sys.path.insert(0,str(CONF))
from near_overlap import alike,record
from check_source import signature
from translate171 import consensus,safe_peaks
from reference import ADDUCTS

def shape(m,h):
    return signature(0,np.asarray(m,dtype=float),np.asarray(h,dtype=float))[1:]

def main():
    initial=read(HERE/'screened.json.gz')
    units={}
    for r in initial:
        eligible=units.setdefault(r['key'],[])
        eligible.append(r)
    # Select first eligible stereoisomer deterministically. One target per normalized structure.
    unique=[min(rr,key=lambda r:r['full']) for k,rr in sorted(units.items())]
    titles={};records=[];sigs=defaultdict(set);reasons=defaultdict(set);reasons_detail=[]
    checks=Counter();counts=Counter();prior_titles=set();prior_source_titles=set()
    def reject(key,reason):
        reasons[key].add(reason)
    def new_record(p,m,h,tag,k,pg):
        if len(m):
            rec=record(p,m,h,tag,k,pg);records.append(rec);sigs[shape(m,h)].add((k,pg))
    for r in unique:
        pg=r['target'];k=r['key']
        for t,ion in [(pg,WET),(pg,INTACT)]+[(a,INTACT) for a in sorted(r['alt'])]:
            q=r['programs'][t][ion]
            for title in q['titles']:
                if title in titles:
                    reject(k,'new accession reuse');reject(titles[title][0],'new accession reuse')
                titles[title]=(k,t,ion)
            for p,m,h in q['per_scan']:new_record(p,m,h,'scan',k,t)
            new_record(q['prec'],q['mz'],q['h'],'consensus',k,t)
    # Hold only previously evaluated panel and approved training/confirmation source accessions.
    src=read(CONF/'custody/confirmation/provenance.json')
    for r in src:prior_source_titles.update(r['wet_titles']+r['intact_titles'])
    sup=read(CONF/'supplemental_train.json.gz')+read(CONF/'supplemental_dev.json.gz')
    for r in sup:prior_source_titles.update(r['wet_source_titles']+r['intact_source_titles'])
    with np.load(BASE/'spectre171/audit/bank_conditions.npz') as z:
        prior_source_titles.update(t for t in z['spectrum_id'] if t)
    prior_titles.update(prior_source_titles)
    # Building full raw signatures for new acquisitions permits detecting reuse at another accession/precursor.
    rx=re.compile(rb'"title":"([^"]+)"')
    todo=set(titles)
    for line in gzip.open(SRC,'rb'):
        mat=rx.search(line);title=mat[1].decode() if mat else ''
        if title not in todo:continue
        atom=json.loads(line);m,w=atom['mzs'],atom['intensities'];k,pg,ion=titles[title]
        sigs[shape(m,w)].add((k,pg))
        todo.remove(title)
        if not todo:break
    assert not todo
    order=sorted(records,key=lambda q:q[0]);prec=[r[0] for r in order]
    for a,b in combinations(order,2):
        if a[4:]==b[4:]:continue
        if alike(a,b):
            why='new within-molecule cross-program near duplicate' if a[4]==b[4] else 'new between-molecule near duplicate'
            reject(a[4],why);reject(b[4],why)
    for ss in sigs.values():
        if len(ss)>1:
            for k,pg in ss:reject(k,'new cross-program or cross-molecule exact shape')
    def old(p,m,v,l,raw=False):
        if not len(m):return
        m=np.asarray(m,dtype=float);v=np.asarray(v,dtype=float)
        if not ((m>0)&(v>0)).any():return
        counts[l]+=1
        for k,pg in sigs.get(shape(m,v),()):
            reject(k,'prior '+l+' exact shape')
        if raw:return
        rr=record(p,m,v,l,'previous','previous')
        for q in order[bisect_left(prec,p-.03):bisect_right(prec,p+.03)]:
            checks[l]+=1
            if alike(q,rr):reject(q[4],'prior '+l+' near duplicate')
    with np.load(BASE/'spectre168/wide/bank.npz') as z:
        for p,m,v in zip(z['prec'],z['mz'],z['wt']):old(float(p),m,v,'R168')
    with np.load(BASE/'spectre171/release/matched_reference.npz') as z:
        ix=z['index'];m=z['mz'];w=z['wt']
        for r in read(BASE/'spectre171/translate/pairs.json')['pairs']:
            for a,p in [('wet_scans','wet_prec'),('dry_scans','dry_prec')]:
                j=np.searchsorted(ix,r[a]);assert np.array_equal(ix[j],r[a])
                mm,ww=consensus(m[j],w[j]);old(r[p],mm,ww,'R171 consensus')
    for r in sup:
        for p,m,w in [('wet_prec','wm','ww'),('dry_prec','dm','dw')]:old(r[p],r[m],r[w],'R173 supplemental')
    for f in ['wet.json','intact.json']:
        p=CONF/'custody/confirmation'/f
        assert sha(p)==read(CONF/'selection.json')['partitions']['confirmation']['files'][p.stem]
        for r in read(p):old(r['precursor_mz'],r['ms2_mzs'],r['ms2_normalized_intensities'],'R173 confirmation')
    for panel in PANELS:
        for r in pq.read_table(panel/'masked.parquet').to_pylist():
            p=float(r['precursor_mz']);m=r['ms2_mzs'];v=r['ms2_normalized_intensities'];prior_titles.add(r['spectrum_id'])
            old(p,m,v,'AP-AU full',True)
            mm,vv=safe_peaks(m,v,p);old(p,mm,vv,'AP-AU retained')
    found=set()
    for line in gzip.open(SRC,'rb'):
        mat=rx.search(line);title=mat[1].decode() if mat else ''
        if title not in prior_source_titles:continue
        atom=json.loads(line);p=float(atom['pepmass']);m,v=atom['mzs'],atom['intensities'];found.add(title)
        old(p,m,v,'previous July full',True)
        mm,vv=safe_peaks(m,v,p);old(p,mm,vv,'previous July retained')
    for title in set(titles)&prior_titles:reject(titles[title][0],'prior acquisition ID reuse')
    keep=[r for r in unique if r['key'] not in reasons]
    outputs=dict(source_raw_titles_screened=len(prior_titles),known_prior_july_titles=len(prior_source_titles),prior_july_titles_found=len(found),
        fresh_rows_before_stereoisomer_dedup=len(initial),unique_normalized_before_scan_audit=len(unique),raw_and_consensus_new_records=len(records),
        new_accessions=len(titles),previous_records=dict(counts),previous_precursor_neighbours=dict(checks),
        excluded={k:sorted(v) for k,v in reasons.items()},retained_by_stratum={s:sum(r['stratum']==s for r in keep) for s in ['S','E']},
        retained_normalized_keys=len(keep),retained_unique_scaffolds=len({r['scaffold'] for r in keep}),source_sha256=sha(SRC))
    zg(HERE/'selected.json.gz',keep);save(HERE/'acquisition_audit.json',outputs);print(outputs,flush=True)
if __name__=='__main__':main()
