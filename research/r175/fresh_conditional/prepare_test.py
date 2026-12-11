from select_cohort import *
from collections import defaultdict
PROP=HERE.parent/'proposal'
INST='BRUKER TIMSTOF PRO 2'
def intact(key,pg,q):
    return dict(molecule_id=key,program=pg,instrument=INST,spectrum_origin='measured',adduct=INTACT,
        precursor_mz=q['prec'],retained_consensus=True,source_ids=q['titles'],ms2_mzs=q['mz'],ms2_normalized_intensities=q['h'])
def main():
    selected=read(HERE/'selected.json.gz')
    wet=[];companions=[];targets=[];manifest=[];previous=defaultdict(dict)
    for r in selected:
        k=r['key'];p=r['target'];q=r['programs'][p][WET];case=k+'@'+p
        wet.append(dict(case=case,key=k,molecule_id=k,program=p,instrument=INST,wet_prec=q['prec'],wm=q['mz'],ww=q['h'],raw_wet=[q['raw']],source_ids=q['titles']))
        for a in sorted(r['alt']):companions.append(intact(k,a,r['programs'][a][INTACT]))
        y=intact(k,p,r['programs'][p][INTACT]);y['case']=case;targets.append(y)
        manifest.append(dict(case=case,key=k,full=r['full'],scaffold=r['scaffold'],stratum=r['stratum'],target=p,wet_ids=q['titles'],
            target_ids=y['source_ids'],alternates={a:r['programs'][a][INTACT]['titles'] for a in sorted(r['alt'])}))
    for r in read(CONF/'supplemental_train.json.gz'):
        previous[r['key']][r['program']]=dict(scaffold=r['scaffold'],atom=intact(r['key'],r['program'],dict(prec=r['dry_prec'],titles=r['intact_source_titles'],mz=r['dm'],h=r['dw'])))
    controls={};new=defaultdict(dict)
    for a in companions:new[a['molecule_id']][a['program']]=a
    for w,entry in zip(wet,manifest,strict=True):
        alts=entry['alternates'];k=entry['key'];sc=entry['scaffold'];p=w['wet_prec']+H2O;opts=[]
        for other in manifest:
            key=other['key'];sources=new[key]
            if key==k or other['scaffold']==sc or other['stratum']!=entry['stratum'] or not set(alts)<=set(sources):continue
            opts.append((np.mean([abs(sources[a]['precursor_mz']-p) for a in alts]),key,sources))
        fallback=not opts
        if fallback:
            for key,src in previous.items():
                if not set(alts)<=set(src) or src[next(iter(alts))]['scaffold']==sc:continue
                opts.append((np.mean([abs(src[a]['atom']['precursor_mz']-p) for a in alts]),key,{a:src[a]['atom'] for a in alts}))
        _,other,src=min(opts,key=lambda t:t[:2])
        controls[w['case']]=[src[a] for a in sorted(alts)]
        entry['shuffled_control']={'original_molecule':other,'fallback_training':fallback,'sources':{a:src[a]['source_ids'] for a in sorted(alts)},
            'absolute_precursor_differences_Da':{a:abs(src[a]['precursor_mz']-p) for a in sorted(alts)}}
    assert len({i for row in manifest for i in row['target_ids']})==sum(len(row['target_ids']) for row in manifest)
    target_ids={i for row in manifest for i in row['target_ids']}
    assert all(not (target_ids&set(a['source_ids'])) for a in companions+[z for zz in controls.values() for z in zz])
    for name,val in [('wet',wet),('companions',companions),('shuffled',controls),('targets',targets)]:zg(HERE/(name+'.json.gz'),val)
    save(HERE/'selection_manifest.json',manifest)
    local=['protocol.md','select_cohort.py','audit.py','prepare_test.py','forecast.py','grade.py','selection_manifest.json',
        'wet.json.gz','companions.json.gz','shuffled.json.gz','targets.json.gz','eligibility_stage.json','acquisition_audit.json']
    pl=['paired_point_lock.json','conditional_release_lock.json','paired_api.py','intact_only.py','paired_points.py','proposals.py']
    save(HERE/'selection_lock.json',dict(local={f:sha(HERE/f) for f in local},proposal={f:sha(PROP/f) for f in pl},
        source=read(HERE/'acquisition_audit.json')['source_sha256'],native_metrics=sha(R174/'parent'/'metrics173.py'),native_study=sha(R174/'study.py')))
if __name__=='__main__':main()
