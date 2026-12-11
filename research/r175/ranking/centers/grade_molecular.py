"""Inject the frozen, observation-only product mass predictions into the native ranking reader."""
from collections import defaultdict
import argparse,gzip,hashlib,json,sys
from pathlib import Path
import numpy as np
from scipy.stats import rankdata
from scipy.special import ndtri
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'oracle'))
from replay import metrics


def reference(project,package):
    from grade import load_inputs
    from features import score_slate
    from rdkit import RDLogger
    RDLogger.DisableLog('rdApp.*')
    slate,folds,groups=load_inputs()
    lookup={(r['key'],r['program']):r for r in json.load(gzip.open(HERE/'historical_predictions.json.gz'))}
    donor_meta=json.loads((HERE.parent/'oracle/index.json').read_text())
    raw={}
    for key in sorted(donor_meta['donors']):
        rows=[]
        for (_,prog),(w,d) in groups[key].items():
            rec=lookup[key,prog];rows.append(dict(d,ms2_mzs=rec['mz'],ms2_normalized_intensities=rec['height'],precursor_mz=w['precursor_mz']+18.010564684))
        raw[key]=score_slate(rows,slate[key]['sm'])[:,1]
    np.savez_compressed(HERE/'adjusted_rival_scores.npz',**raw)
    ref_replay()


def ref_replay():
    idx=json.loads((HERE.parent/'oracle/index.json').read_text())
    result={};data=np.load(HERE/'adjusted_rival_scores.npz');old=[];new=[];groups=[]
    for key,d in sorted(idx['donors'].items()):
        mat=np.load(HERE.parent/'oracle/data'/(key+'.npz'))
        base=(mat['matrix'].astype('f8')@mat['weights'][:,idx['arms'].index('R174')]).astype('f4')
        args=(d['truth'],d['hard_rival'])
        a,b=metrics(base,*args),metrics(data[key],*args)
        result[key]={'parent':a,'corrected':b};old.append([a[m] for m in ('mrr25','win','first','top3')]);new.append([b[m] for m in ('mrr25','win','first','top3')]);groups.append(d['scaffold'])
    aa,bb=np.array(old),np.array(new)
    _,id=np.unique(groups,return_inverse=True);ng=max(id)+1;rng=np.random.default_rng(175)
    draws=rng.integers(0,ng,(8000,ng));den=np.bincount(id)[draws].sum(1)
    table={}
    for i,k in enumerate(('mrr25','win','first','top3')):
        difference=bb[:,i]-aa[:,i]
        boot=np.bincount(id,weights=difference)[draws].sum(1)/den
        table[k]=dict(parent=float(aa[:,i].mean()),corrected=float(bb[:,i].mean()),change=float(difference.mean()),
                scaffold_ci95=np.quantile(boot,[.025,.975]).tolist())
    (HERE/'reference_rank.json').write_text(json.dumps(dict(summary=table,ranks=result),indent=2))
    print('reference',table,flush=True)


def ordinary(project,package):
    from grade162 import official
    from common162 import cases,write_orders
    from rank import arrays,WATER
    from evidence171 import structure_evidence
    from score171 import slate
    from translate171 import Translator,H2O
    from rdkit import RDLogger
    RDLogger.DisableLog('rdApp.*')
    snapshots={'AP':'spectre166/panel','AQ':'spectre166/external/full_panel'}
    pred={r['spectrum_id']:r for r in json.load(gzip.open(HERE/'ordinary_predictions.json.gz'))};orders={};vec={}
    cf=json.loads((project/'spectre169/slates/verified.json').read_text())['opposite_panel_coef']
    zscore=lambda x: ndtri((rankdata(x,method='average')-.5)/len(x))
    for tag,mask in snapshots.items():
        for q,rs in sorted(cases(project/mask/'masked.parquet').items()):
            with np.load(project/'spectre168/pools/broad'/tag/(q+'.npz')) as f:
                sm=f['sm'];prior,x=arrays(f,any(r['adduct'] in WATER for r in rs))
                ix=np.argsort(-(prior+x@np.asarray(cf[tag])),kind='stable')
            rr=[]
            for r in rs:
                if r['spectrum_id'] not in pred:continue
                p=pred[r['spectrum_id']];rr.append(dict(r,precursor_mz=r['precursor_mz']+H2O,adduct='[M+H]+',
                    ms2_mzs=p['mz'],ms2_normalized_intensities=p['height']))
            v=np.zeros(len(ix))
            if rr:
                sm2,fp,_=slate(tag,q);np.testing.assert_array_equal(sm2,sm)
                actual=structure_evidence(rr,sm,fp)[0];old=np.load(project/'spectre171/scoring'/tag/(q+'.npz'))['copy']
                v=zscore(actual[ix])-zscore(old[ix])
            vec[q]=v;order=np.argsort(-(v-np.log(np.arange(1,len(v)+1))),kind='stable')
            orders[q]=sm[ix[order[:25]]].tolist()
    np.savez_compressed(HERE/'ordinary_adjusted_deltas.npz',**vec);write_orders(HERE/'corrected_top25.csv',orders)
    (HERE/'molecular_lock.json').write_text(json.dumps(dict(prediction_sha256=hashlib.sha256((HERE/'corrected_top25.csv').read_bytes()).hexdigest(),
                   spectra_sha256=hashlib.sha256((HERE/'ordinary_predictions.json.gz').read_bytes()).hexdigest()),indent=2))
    official_scores={}
    for tag,folder in snapshots.items():
        gold=json.loads((project/folder/'answers.json').read_text())
        official_scores[tag]=official(sorted(gold),gold,orders)
    (HERE/'organizer.json').write_text(json.dumps(official_scores,indent=2));ordinary_replay()


def ordinary_replay():
    v=np.load(HERE/'ordinary_adjusted_deltas.npz');meta=json.loads((HERE.parent/'ordinary/inputs.json').read_text())['meta']
    original=json.loads((HERE.parent/'ordinary/molecular_results.json').read_text())['ranks'];ranks={}
    for q,r in meta.items():
        target=set(r['true_positions']);order=np.argsort(-(v[q]-np.log(np.arange(1,len(v[q])+1))),kind='stable')
        ranks[q]=dict(parent=original[q]['parent'],R174=original[q]['R174'],corrected=next((i for i,k in enumerate(order,1) if k in target),0))
    stats={}
    for t in ['AP','AQ']:
        stats[t]={}
        for arm in ['parent','R174','corrected']:
            a=np.array([x[arm] for q,x in ranks.items() if q.startswith(t)]);ok=(a>0)&(a<=25)
            stats[t][arm]=dict(mrr25=float((1/a[ok]).sum()/len(a)),first=int(sum(a==1)),top3=int(sum((a>0)&(a<=3))),top25=int(ok.sum()))
    score=json.loads((HERE/'organizer.json').read_text())
    assert all(abs(score[t]-stats[t]['corrected']['mrr25'])<1e-12 for t in stats)
    (HERE/'ordinary_rank.json').write_text(json.dumps(dict(stats=stats,ranks=ranks),indent=2));print('ordinary',stats,flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['reference','ordinary','replay']);p.add_argument('project',nargs='?',type=Path);p.add_argument('package',nargs='?',type=Path);a=p.parse_args()
    if a.mode=='replay':ref_replay();ordinary_replay()
    else:(reference if a.mode=='reference' else ordinary)(a.project,a.package)
