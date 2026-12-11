"""Describe the paired difference between the two already-graded, independently registered policies."""
import argparse
import csv
from math import isclose
from pathlib import Path
from judge import HERE,commit,read,sha,summarize,validate_file


def compare(tag):
    official=HERE/'results'/tag;second=HERE/'secondary'/tag
    primary=read(official/'scorecard.json');challenger=read(second/'scorecard.json')
    validate_file(official/'lock.json',primary['prediction_lock_sha256']);validate_file(second/'lock.json',challenger['scorecard_parent_lock_sha256'])
    validate_file(official/'case_ranks.csv',primary['case_ranks_sha256']);validate_file(second/'case_ranks.csv',challenger['case_ranks_sha256'])
    assert primary['outcome_sha256']==challenger['truth_sha256']
    def ranks(path):
        with path.open() as f:return {r['molecule_id']:r for r in csv.DictReader(f)}
    a=ranks(official/'case_ranks.csv');b=ranks(second/'case_ranks.csv');assert set(a)==set(b)
    groups={}
    for c in sorted(a):
        assert a[c]['r167']==b[c]['r167'] and a[c]['group']==b[c]['group']
        row=(c,int(a[c][primary['primary']] or 0),int(b[c]['secondary'] or 0))
        for label in ('all',a[c]['group']):groups.setdefault(label,[]).append(row)
    stats={}
    for label,rows in groups.items():
        d=summarize(rows)
        assert isclose(d['baseline'],primary['statistics'][label][primary['primary']]['official_mrr25'])
        assert isclose(d['primary'],challenger['statistics'][label]['official_mrr25'])
        stats[label]=dict(n=d['n'],registered_primary=d['baseline'],registered_secondary=d['primary'],secondary_minus_primary=d['delta'],
                          paired_bootstrap_95=d['paired_bootstrap_95'],improved=d['improved'],harmed=d['harmed'],tied=d['tied'],
                          secondary_top25_only=sum(bool(v) and not u for c,u,v in rows),primary_top25_only=sum(bool(u) and not v for c,u,v in rows))
    d=dict(panel=tag,use='Descriptive paired comparison of two separately registered policies. Does not select the primary or affect the gate.',
           primary_scorecard_sha256=sha(official/'scorecard.json'),secondary_scorecard_sha256=sha(second/'scorecard.json'),groups=stats)
    commit(second/'versus_registered_primary.json',d,True);print(tag,stats['all'],flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('tag',choices=['AR','AS','AT']);a=p.parse_args();compare(a.tag)
