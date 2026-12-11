"""Reconstruct grouped OOF margins for the strongest rescued and all lost AP/AQ hits."""
from pathlib import Path
import numpy as np
from common162 import cases,read,read_orders,save,sha
from grade162 import correct
from vertex import BASE,MASKS,load_queries
from rank_swap import HERE,mat
from explain import compare

NAMES=('calibrated_graph','same_formula_calibrated_graph','physical_rival_score','dehydration_graph',
       'wide_measured_signal_0','wide_measured_signal_1','wide_measured_signal_2','negative_mass_residual',
       'median_agreement','interaction_graph_wide','disagreement','water_graph','water_dehydration',
       'water_wide','membership_in_head','prior_slope_residual')

def run():
    fit=read(HERE/'fitted.json');replay=read(HERE/'oof.json')['ranks']
    result={}
    for tag in ('AP','AQ'):
        queries=load_queries(tag,with_truth=True);rows=cases(MASKS[tag]);gold=read(MASKS[tag].parent/'answers.json')
        rescued=[c for c in queries if replay['parent'][c]==0 and replay['swap'][c]>0]
        lost=[c for c in queries if replay['parent'][c]>0 and replay['swap'][c]==0]
        study=([min(rescued,key=lambda c:(replay['swap'][c],c))] if rescued else [])+sorted(lost)
        for c in study:
            q=queries[c];x,prior=mat(q);fold=fit['folds'][c];w=np.array(fit['weights_by_fold'][fold])
            scores=prior+x@w;order=np.argsort(-scores,kind='stable')
            target=next(i for i,s in enumerate(q.sm) if correct(gold[c],s));position=1+int(np.flatnonzero(order==target)[0])
            if (position if position<=25 else 0)!=replay['swap'][c]:raise ValueError('OOF rank mismatch')
            rival=int(order[25 if position<=25 else 24]);contributions=(x[target]-x[rival])*w
            delta=float(scores[target]-scores[rival]);baseline=float(prior[target]-prior[rival])
            if not np.isclose(delta,baseline+contributions.sum(),atol=1e-10):raise ValueError('Reranker margin mismatch')
            case=dict(incumbent_rank=replay['parent'][c],swap_rank=position,rival_swap_rank=26 if position<=25 else 25,
                  rival_incumbent_rank=1+rival if rival<25 else 0,target_row=target,rival_row=rival,
                  paired_score_margin=delta,prior_contribution=baseline,
                  residual_contributions={k:float(v) for k,v in zip(NAMES,contributions)},
                  raw_physical_margin=compare(rows[c],q.sm,target,rival))
            result[c]=case
    save(HERE/'oof_margin_audit.json',dict(labels='AP/AQ development only, selected after grouped OOF evaluation',
        selection='Best-ranked new hit from each panel, and every lost incumbent hit. The rival is the closest decision-boundary alternative, rank 26 for an admitted target and rank 25 for an excluded target.',
        interpretation='The first margin is the exact fitted selection score. The nested measured-peak margin explains the raw physical submodel only; its downstream percentiles depend on all other candidates.',
        inputs=dict(fitted=sha(HERE/'fitted.json'),grades=sha(HERE/'oof.json')),cases=result))
if __name__=='__main__':run()
