"""Decompose the frozen 25th-place score against each newly reachable AS target after release."""
import csv
import numpy as np
from common162 import identity,read,read_orders,save,sha
from rank import HERE,arrays


def main():
    parent=HERE.parents[1]
    evidence=parent/'eval/secondary/AS'
    source=parent/'eval/availability/full_panel'
    card=read(evidence/'scorecard.json')
    expected=read(HERE/'AS/orders/commitment.json')
    policy=read(HERE/'policy.json');w=np.asarray(policy['coefficients']['physical_and_sources']['coef'])
    assert policy['chosen']=='physical_and_sources/full'
    assert sha(HERE/'policy.json')==expected['policy_sha256'] and sha(evidence/'lock.json')==card['scorecard_parent_lock_sha256']
    assert sha(HERE/'AS/orders/selected.csv')==expected['files']['selected.csv']
    assert sha(evidence/'case_ranks.csv')==card['case_ranks_sha256']
    assert sha(source/'private/answers.json')==card['truth_sha256']
    gold=read(source/'private/answers.json');head=read_orders(HERE/'AS/orders/selected.csv')
    manifest=read(HERE/'AS/manifest.json');case_rows=list(csv.DictReader((evidence/'case_ranks.csv').open()))
    resolved=[]
    for row in case_rows:
        if (row['in_broad'],row['in_280'])!=('1','0'):continue
        name=row['molecule_id']; assert not row['secondary']
        loc=HERE/'AS'/(name+'.npz');assert sha(loc)==manifest['queries'][name]['sha256']
        target={identity(s) for s in gold[name]['smiles']}
        with np.load(loc) as f:
            viable=np.flatnonzero(np.isin(f['key'],[k[0] for k in target]))
            sm=f['sm'];eligible=[i for i in viable if identity(str(sm[i])) in target]
            assert eligible and not f['augmented'][eligible].any()
            prior,x=arrays(f,row['group']=='water_loss')
        scores=prior+x@w;ranks=np.argsort(-scores,kind='stable')
        assert sm[ranks[:25]].tolist()==head[name]
        hits=np.flatnonzero(np.isin(ranks,eligible))
        r=int(hits[0]); assert r>=25
        cut=ranks[24];i=ranks[r];pieces=(x[cut]-x[i])*w
        comps=dict(prior=float(prior[cut]-prior[i]),route_quality=float(pieces[:3].sum()),
                   fragment_evidence=float(pieces[3:8].sum()),outsider_offset=float(pieces[8]),water_by_rarity=float(pieces[9]))
        total=float(scores[cut]-scores[i]); assert abs(sum(comps.values())-total)<1.e-11
        resolved.append(dict(case=name,group=row['group'],rank=r+1,slate=len(scores),threshold_gap=total,**comps,
                             other=comps['outsider_offset']+comps['water_by_rarity']))
    assert len(resolved)==12
    summary={}
    for group in ('all','water_loss','other'):
        rows=[row for row in resolved if group=='all' or group==row['group']]
        rr=[r['rank'] for r in rows]
        summary[group]=dict(n=len(rows),top25=sum(r<=25 for r in rr),rank_min=min(rr),rank_median=float(np.median(rr)),rank_max=max(rr),
                            medians={col:float(np.median([r[col] for r in rows])) for col in ('threshold_gap','prior','route_quality','fragment_evidence','outsider_offset','water_by_rarity','other')})
    save(HERE/'AS/postgrade_outsider_decomposition.json',dict(description='Positive gaps favor rank 25. Per-query components sum to total; marginal medians need not. Water by rarity is reported separately as in the development diagnostic.',policy_sha256=sha(HERE/'policy.json'),official_scorecard_sha256=sha(evidence/'scorecard.json'),code_sha256=sha(__file__),summary=summary,cases=resolved))
    print(summary,flush=True)


if __name__=='__main__':main()
