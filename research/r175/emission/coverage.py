"""Evaluate the separate cutoff-coverage endpoint using only the registered calibration options to select."""
import json
from pathlib import Path
import gzip
import joblib
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits
from emission import ROOT,records,get_lock,parents,encode,predict,grade,changes,write,sha,decide,TOL
from metrics173 import measured_assignment


def bound(f,base):
    d=pd.DataFrame(dict(key=f.key, gain=f.strong_matched_count-base.strong_matched_count,
        new=f.n_new_emitted_strong-base.n_new_emitted_strong,den=f.measured_strong_count))
    d=d.groupby('key')[['gain','new','den']].sum()
    v=d.to_numpy();rng=np.random.default_rng(175);bs=v[rng.integers(0,len(v),(6000,len(v)))].sum(1)
    return dict(measured_strong_recall_difference=float(sum(v[:,0])/sum(v[:,2])),
        cluster_ci95_recall=np.quantile(bs[:,0]/bs[:,2],[.025,.975]).tolist(),
        cluster_ci95_net_strong_counts=np.quantile(bs[:,0],[.025,.975]).tolist(),
        cluster_ci95_new_strong_counts=np.quantile(bs[:,1],[.025,.975]).tolist(),
        improved=int((d.gain>0).sum()),lost=int((d.gain<0).sum()),tied=int((d.gain==0).sum()))


def mechanism(rows,cs,w,means):
    details=[]
    for r,c in zip(rows,cs,strict=True):
        oldm,oldh=c['base_mz'],c['base_h'];newm,newh,_=decide(c,c['full'],means,w)
        _,before=measured_assignment(oldm,oldh,r['dm'],r['dw'])
        _,after=measured_assignment(newm,newh,r['dm'],r['dw'])
        newly=~(abs(r['dm'][:,None]-c['old'])<=TOL).any(1)
        for j in np.flatnonzero((r['dw']>=.5)&((before>=0)!=(after>=0))):
            details.append(dict(key=r['key'],program=r['program'],measured_mz=float(r['dm'][j]),
                measured=float(r['dw'][j]),original_mass_roster=not newly[j],gained=after[j]>=0,
                R174_height=0 if before[j]<0 else float(oldh[before[j]]),
                coverage_policy_height=0 if after[j]<0 else float(newh[after[j]])))
    return pd.DataFrame(details)


def main():
    opts=json.loads((ROOT/'lock.json').read_text())['options']
    eligible=[d for d in opts if d['selection']]
    best=min(eligible,key=lambda x:(-x['counts']['n_new_emitted_strong'],-x['counts']['strong_matched_count'],x['comparison']['violation']))
    assert not best['fixed']
    w=best['anchor'];write('coverage_lock.json',dict(chosen=best,source_sha256=sha(ROOT/'lock.json'),code_sha256=sha(Path(__file__)),
        protocol_sha256=sha(ROOT/'coverage_protocol.md')))
    p,g,h=get_lock();bs=parents();weights=joblib.load(ROOT/'emission_heads.joblib');out={}
    for name,rows in records().items():
        cs=encode(rows,bs,g,h,p);predict(cs,weights)
        parent,_,_=grade(rows,cs,weights[1],'R171')
        baseline,old,_=grade(rows,cs,weights[1],'R174')
        report,frame,tr=grade(rows,cs,weights[1],'full',w,False)
        even,_,_=grade(rows,cs,weights[1],'even',w,False)
        checks=dict(doubled_new_and_at_least_three_more=report['counts']['n_new_emitted_strong']>=max(2*baseline['counts']['n_new_emitted_strong'],baseline['counts']['n_new_emitted_strong']+3),
              no_loss_in_total_strong_matches=report['counts']['strong_matched_count']>=baseline['counts']['strong_matched_count'])
        trace=mechanism(rows,cs,w,weights[1])
        counts=dict(strong_gain=int((trace.gained==True).sum()),strong_loss=int((trace.gained==False).sum()),
            gained_in_old_roster=int((trace.gained&trace.original_mass_roster).sum()),lost_in_old_roster=int((~trace.gained&trace.original_mass_roster).sum()))
        trace.to_csv(ROOT/(name+'_coverage_transitions.csv.gz'),index=False,compression={'method':'gzip','mtime':0})
        if name=='clean':pd.DataFrame(tr).to_csv(ROOT/'coverage_77.csv.gz',index=False,compression={'method':'gzip','mtime':0})
        assert counts['strong_gain']-counts['strong_loss']==report['counts']['strong_matched_count']-baseline['counts']['strong_matched_count']
        out[name]=dict(R171=parent,R174=baseline,new=report,even=even,coverage_checks=checks,
            primary_checks=changes(parent['metrics'],report['metrics']),paired=bound(frame,old),transitions=counts)
        print(name,w,baseline['counts'],report['counts'],checks,counts,flush=True)
    write('coverage.json',out)
if __name__=='__main__':
    with threadpool_limits(1):main()
