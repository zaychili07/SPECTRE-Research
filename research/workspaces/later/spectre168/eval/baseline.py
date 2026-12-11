"""Run the immutable R167 working ranker on new masked ordinary Enveda panels."""
import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path
from rdkit import RDLogger
from common162 import cases,identity,read,read_orders,save,sha

HERE=Path(__file__).resolve().parent
BASE=HERE.parents[1]
PREVIOUS=BASE/'spectre167/confirmation'
FROZEN=BASE/'spectre166/validation'
STAGES=BASE/'spectre165/prospective'

def same_file(src,dst):
    if dst.exists():
        if sha(src)!=sha(dst):raise ValueError(f'Stale stage input {dst}')
    else:
        dst.symlink_to(src)

def start(argv,log):
    handle=log.open('ab')
    proc=subprocess.Popen([str(x) for x in argv],stdout=handle,stderr=subprocess.STDOUT,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'})
    handle.close()
    return proc

def run(tag):
    primary=tag=='AS'
    out=HERE/('fresh' if primary else 'supplement');work=out/'work';pred=out/'predictions';logs=out/'logs'
    panel=HERE/'availability'/('full_panel' if primary else 'original_full_panel')
    for d in [work,pred,logs]:d.mkdir(exist_ok=True,parents=True)
    spec=read(panel/'split.json');mask=panel/'masked.parquet'
    if sha(mask)!=spec['masked_sha256']:raise ValueError('Invalid fresh mask')
    queries=cases(mask);n=len(queries)
    if not (24<=n<=48 if primary else 1<=n<=9) or not all(q.startswith(tag) for q in queries):
        raise ValueError('Cohort assignment/count mismatch')
    inputs=read(PREVIOUS/'policy.json')['files_sha256']
    for name,h in inputs.items():
        if sha(BASE/name)!=h:raise ValueError('R167 parent input changed: '+name)
    if (work/'answers.json').exists():raise ValueError('Ground truth must remain outside inference')
    for f in ('masked.parquet','split.json'):same_file(panel/f,work/f)
    print('sealed mask',tag,n,sha(mask),flush=True)
    def spawn(script,args,label):
        return start([sys.executable,script,*args],logs/(label+'.log'))
    def do(script,args,label):
        status=spawn(script,args,label).wait()
        if status:raise RuntimeError(f'{label} failed with status {status}')
    concurrently=[]
    if not (work/'native/submission.csv').exists():
        concurrently.append((spawn(FROZEN/'native.py',[work],'native'),'native'))
    if not (work/'fp/index.json').exists():
        concurrently.append((spawn(HERE/'fingerprint_cache.py',[mask,work/'fp','--warm',HERE/'warm_fp'],'fp'),'fp'))
    for proc,label in concurrently:
        if proc.wait():raise RuntimeError(f'{label} failed')
    for d in ('incumbent','aux','blocks'):(work/d).mkdir(exist_ok=True)
    if not (work/'ordinary_commitment.json').exists():
        for attempt in range(4):
            job=spawn(STAGES/'isolated_base.py',[work,'--limit','1'],'r154')
            if job.wait()==0:break
            print('Resuming completed native rows after worker stopped',attempt+1,flush=True)
        else:raise RuntimeError('R154 interrupted repeatedly')
        do(STAGES/'complete_ordinary.py',[work,'--timeout','10'],'r159')
    ensemble=work/'ensemble';fusion=ensemble/'predictions/blind/primary.csv'
    if not (fusion.parent/'lock.json').exists():
        do(PREVIOUS/'ensemble.py',[work,ensemble],'fusion')
    same_file(fusion,work/'fusion.csv')
    def ordinary(script,args,label):
        argv=['bash','-c','source spectre166/env.sh && export PYTHONDONTWRITEBYTECODE=1 && exec "$@"','python',sys.executable,script,*args]
        if start(argv,logs/(label+'.log')).wait():raise RuntimeError(f'{label} failed')
    if not (pred/'r166.csv').exists():
        temp=pred/'r166.part.csv'
        ordinary(BASE/'spectre166/apply.py',['--test',mask,'--baseline',work/'r159/primary.csv','--fusion',work/'fusion.csv',
                '--front',work/'index/fronts.json.gz','--output',temp,'--workers','1','--selection',BASE/'spectre166/deliver/SPECTRE_R166_policy.json'],'r166')
        temp.replace(pred/'r166.csv')
    if not (pred/'r167.csv').exists():
        temp=out/'adduct';temp.mkdir(exist_ok=True)
        ordinary(BASE/'spectre167/adduct/adduct167.py',['raw','--masked',mask,'--baseline',pred/'r166.csv','--out',temp],'r167')
        shutil.copyfile(temp/'strong.csv',pred/'r167.part.csv');(pred/'r167.part.csv').replace(pred/'r167.csv')
    a,b=(read_orders(pred/f) for f in ('r166.csv','r167.csv'))
    water={'[M-H2O+H]+','[M-2H2O+H]+','[M-H2O-H]-'}
    if set(a)!=set(queries) or set(b)!=set(queries):raise ValueError('Masked IDs do not match output IDs')
    for q in queries:
        targets={identity(s) for s in b[q]}
        if len(targets)!=25 or None in targets or set(a[q])!=set(b[q]):
            raise ValueError('R167 returned a different membership')
        if not any(row.get('adduct') in water for row in queries[q]) and a[q]!=b[q]:
            raise ValueError('R167 changed a non-water-loss ranking')
    block_manifest=out/'broad_blocks_commitment.json'
    block_hashes={q:sha(work/'blocks'/(q+'.zst')) for q in sorted(queries)}
    source_blocks={'mask_sha256':sha(mask),'query_blocks':block_hashes}
    if block_manifest.is_file() and read(block_manifest)!=source_blocks:
        raise ValueError('Frozen list of original PubChem query blocks changed')
    save(block_manifest,source_blocks)
    files=[panel/'split.json',mask,pred/'r166.csv',pred/'r167.csv',PREVIOUS/'policy.json',HERE/'baseline.py',HERE/'fingerprint_cache.py',PREVIOUS/'ensemble.py',block_manifest,
           HERE/'R167_frozen_limits.json',HERE/'availability/protocol.json']
    files.extend(work/f for f in ('native/spectre_r144_run.json','native/submission.csv','fp/index.json','base.json.gz','index/fronts.json.gz','r159/primary.csv','ordinary_commitment.json','fusion.csv','ensemble/predictions/blind/lock.json'))
    files.extend(BASE/f for f in inputs)
    lock=dict(panel=tag,cases=n,mask=sha(mask),source_split_sha256=sha(panel/'split.json'),private_truth_sha256_from_split=spec['answers_sha256'],
              files={str(p.relative_to(BASE)):sha(p) for p in files},no_answers_in_scoring_space=not (work/'answers.json').exists())
    dest=out/'baseline_lock.json'
    if dest.exists() and read(dest)!=lock:raise ValueError('Would replace a different R167 baseline commitment')
    save(dest,lock);print('SEALED',tag,n,sha(dest),flush=True)

if __name__=='__main__':
    RDLogger.DisableLog('rdApp.*')
    p=argparse.ArgumentParser();p.add_argument('panel',choices=('AS','AT'));run(p.parse_args().panel)
