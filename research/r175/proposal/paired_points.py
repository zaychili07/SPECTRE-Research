"""Conditional point-height experiment using measured intact MS/MS at other energies."""
import argparse,sys
from pathlib import Path
from collections import defaultdict
import pandas as pd
import numpy as np
from scipy.stats import wasserstein_distance
from threadpoolctl import threadpool_limits
import proposals as eg
from proposals import HERE,H2O,TOL,nom,sha,save,zipped



def donors(rows):
    from vertices import peer_index
    peers=peer_index(rows);group=defaultdict(dict)
    for j,r in enumerate(rows):group[r['key']][r['program']]=j
    for i,r in enumerate(rows):
        other=[j for j in peers[i] if abs(rows[j]['dry_prec']-r['wet_prec']-H2O)<=TOL]
        prog={rows[j]['program'] for j in other}
        ids='dry_scans' if 'dry_scans' in r else 'intact_source_titles'
        assert all(set(r[ids]).isdisjoint(rows[j][ids]) for j in other)
        pool=[(k,p) for k,p in group.items() if prog and set(p)>=prog|{r['program']} and rows[p[r['program']]]['scaffold']!=r['scaffold']
              and all(abs(rows[p[pr]]['wet_prec']-rows[p[r['program']]]['wet_prec'])<=TOL for pr in prog)]
        if not pool:yield [],[];continue
        _,p=min(pool,key=lambda v:(abs(rows[v[1][r['program']]]['wet_prec']-r['wet_prec']),v[0]))
        yield other,[p[pr] for pr in sorted(prog)]


def prep(rows,bs,gaps,heads,policy,need_control=True):
    from study import components,output
    from mechanism import initial_score
    from vertices import targets
    cells=components(rows,bs,gaps,heads)
    for r,c,(peers,control) in zip(rows,cells,donors(rows),strict=True):
        pm,ph=output(c,r['wet_prec']);c['parent_out']=(pm,ph)
        ix=np.flatnonzero(~c['old_allowed']);priority=initial_score(c,policy);extra=c['m'][ix[np.argsort(-priority[ix],kind='stable')]]
        cur=np.array(list(map(float,r['program'].split('|'))))
        for lab,js in [('authentic',peers),('mismatched',control)]:
            if not js or (lab=='mismatched' and not need_control):c[lab]=None;continue
            raw=(np.concatenate([rows[j]['dm'] for j in js]),np.concatenate([rows[j]['dw'] for j in js]),
                 np.zeros(sum(len(rows[j]['dw']) for j in js),int))
            add,_,_=nom(raw,None,c['m'],r['wet_prec'])
            k=min(32,len(extra),len(add));roster=np.sort(np.r_[c['old'],extra[:len(extra)-k],add[:k]])
            prior=np.zeros(len(roster));idx=np.searchsorted(roster,pm);np.testing.assert_equal(roster[idx],pm);prior[idx]=ph
            weights=[];signals=[]
            for j in js:
                alt=np.array(list(map(float,rows[j]['program'].split('|'))))
                weights.append(1/(1+wasserstein_distance(cur,alt)/20))
                signals.append(targets(roster,rows[j]['dm'],rows[j]['dw']))
            signal=np.average(signals,weights=weights,axis=0);c[lab]=(roster,prior,signal)
    return cells


def decode(c,which,share):
    base=c['parent_out']
    if not share or c[which] is None:return base
    m,h,src=c[which];d=(1-share)*h+share*src
    if not d.max():return base
    d/=d.max();order=np.argsort(-d,kind='stable');use=np.sort(order[d[order]>0][:40])
    return m[use],d[use]


def grade(rows,cells,share,arm):
    from study import metrics,summarize
    from metrics173 import measured_assignment
    vals=[];counts=defaultdict(int)
    for r,c in zip(rows,cells,strict=True):
        pm,ph=decode(c,arm,share);mt=metrics(r,c,pm,ph)
        _,ix=measured_assignment(pm,ph,r['dm'],r['dw'])
        cnt=(ix>=0)&(r['dw']>=.5);orig=~np.any(abs(r['dm'][:,None]-c['m'])<=TOL,axis=1)
        counts['strong_in_output']+=int(cnt.sum());counts['R174_missing_strong_emitted']+=int((cnt&orig).sum())
        counts['measured_strong']+=int((r['dw']>=.5).sum());counts['rows_with_alternate']+=int(c[arm] is not None)
        vals.append(dict(key=r['key'],program=r['program'],**mt))
    f=pd.DataFrame(vals)
    return dict(means=summarize(f),counts=dict(counts)),f


def run(base):
    sys.path.insert(0,str(base))
    from study import raw_view,peer_index,parents,load_rows,partition,get_lock,changes,paired
    eg.raw_view=raw_view;eg.peer_index=peer_index
    p,g,h=get_lock();bs=parents();tr=load_rows('train');fit=[r for r in tr if partition(r)]
    cs=prep(fit,bs,g,h,p,False);parent,_=grade(fit,cs,0,'authentic');opts=[]
    for w in (.25,.5,.75):
        proc,_=grade(fit,cs,w,'authentic');opts.append(dict(share=w,**proc,**changes(parent['means'],proc['means'])))
    best=min(opts,key=lambda a:(not a['passes'],a['violation'],a['means']['strong_shortfall']))
    save(HERE/'paired_point_lock.json',dict(fit_options=opts,share=best['share'],sha={n:sha(HERE/n) for n in
        ('paired_point_protocol.md','paired_points.py','intervention.py','proposals.py')}))
    print('fit',best['share'],best['deltas'],flush=True);out={}
    for name in ('calibration','historical','clean_dev'):
        rows=[r for r in tr if not partition(r)] if name=='calibration' else load_rows('historical') if name=='historical' else [r for r in load_rows('dev') if r['key']!='HVKAFWVJCVJLRM']
        cs=prep(rows,bs,g,h,p,True)
        fore=[]
        for r,c in zip(rows,cs,strict=True):
            pred={}
            for arm,share in [('parent',0),('authentic',best['share']),('mismatched',best['share'])]:
                pm,ph=decode(c,arm,share);pred[arm]=[pm.tolist(),ph.tolist()]
            fore.append(dict(key=r['key'],program=r['program'],arms=pred))
        predfile=HERE/(name+'_paired_point_forecasts.json.gz');zipped(predfile,fore)
        b,f0=grade(rows,cs,0,'authentic');f0['arm']='parent';res=dict(parent=b,forecast_sha256=sha(predfile))
        for lab in ('authentic','mismatched'):
            a,f=grade(rows,cs,best['share'],lab);f['arm']=lab
            res[lab]=dict(**a,comparison=changes(b['means'],a['means']),paired=paired(pd.concat([f0,f]),'parent',lab))
        out[name]=res;save(HERE/'paired_point_results.json',out)
        print(name,res['authentic']['comparison'],res['authentic']['counts'],flush=True)
        if name=='calibration' and not res['authentic']['comparison']['passes']:break

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('r174',type=Path)
    with threadpool_limits(1):run(p.parse_args().r174.resolve())
