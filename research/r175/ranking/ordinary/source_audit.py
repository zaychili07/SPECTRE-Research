"""Look up independent intact measurements only for the named historical masked water-loss queries."""
import argparse,gzip,json,re
from collections import defaultdict
from pathlib import Path
HERE=Path(__file__).resolve().parent


def main(project,archive,package):
    rows=[json.loads(s) for s in gzip.open(package/'inputs/ordinary_wet.jsonl.gz')]
    work=project/'spectre166/external/full_panel'
    a=json.loads((work/'answers.json').read_text());pr=json.loads((work/'provenance.json').read_text())
    wanted={r['molecule_id'] for r in rows}; lookup={k:q for q in wanted for k in a[q]['raw_keys']}
    pattern=re.compile(rb'"inchikey":"([^"]+)"')
    kept=defaultdict(list)
    for s in gzip.open(archive):
        key=pattern.search(s)
        if not key:continue
        f=key.group(1).decode();q=lookup.get(f[:14])
        if q is None:continue
        rec=json.loads(s);kept[q].append({k:rec.get(k) for k in ('title','inchikey','instrument','adduct','collision_energies','pepmass','mzs','intensities')})
    matches={};summary={}
    for q in sorted(wanted):
        wet=[r for r in kept[q] if r['title'] in pr[q]['titles'] and r['adduct']=='[M-H2O+H]+']
        if not wet:raise ValueError(q)
        intact=[r for r in kept[q] if r['adduct']=='[M+H]+']
        m={r['title']:[d for d in intact if d['inchikey']==r['inchikey'] and d['instrument']==r['instrument']
            and d['collision_energies']==r['collision_energies'] and abs(float(d['pepmass'])-float(r['pepmass'])-18.010565)<.05] for r in wet}
        matches[q]=m;summary[q]=dict(query_wet=len(wet),source_records=len(kept[q]),intact=len(intact),
            any_matching_intact=sum(bool(x) for x in m.values()),adducts=sorted({r['adduct'] for r in kept[q]}))
    (HERE/'source_audit.json').write_text(json.dumps(summary,indent=2))
    with gzip.open(HERE/'historical_pairs.json.gz','wt') as f:json.dump(matches,f,separators=(',',':'))
    print('queries',len(summary),'any intact',sum(s['intact']>0 for s in summary.values()),'matches',sum(s['any_matching_intact'] for s in summary.values()),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('project',type=Path);p.add_argument('archive',type=Path);p.add_argument('package',type=Path)
    a=p.parse_args();main(a.project,a.archive,a.package)
