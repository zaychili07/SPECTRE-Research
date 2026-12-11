import argparse,csv,hashlib,gzip,json,re,sys
from collections import defaultdict,Counter
from pathlib import Path
import numpy as np
import pyarrow.parquet as pq
from rdkit import Chem,RDLogger
from rdkit.Chem.Scaffolds import MurckoScaffold
from common162 import identity

HERE=Path(__file__).resolve().parent
BASE=Path('/workspace/scratch/55dc287f2409'); R174=Path('/tmp/spectre174.KUqdCugJ/package')
SRC=Path('/tmp/r165-21346580-enveda-180-filtered.jsonl.gz')
CONF=BASE/'spectre173/confirmation'
H2O=18.010564684; WET='[M-H2O+H]+';INTACT='[M+H]+'
RX=re.compile(rb'"inchikey":"([A-Z]{14})-')
PANELS=[BASE/'spectre166/panel',BASE/'spectre166/external/full_panel',BASE/'spectre167/next_holdout/full_panel',BASE/'spectre168/eval/availability/full_panel',BASE/'spectre168/eval/availability/original_full_panel',BASE/'spectre169/eval/availability/full_panel']
def h(s):return hashlib.sha256(s.encode()).hexdigest()
def sha(p):
 with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):return json.load((gzip.open if str(p).endswith('.gz') else open)(p,'rt'))
def save(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def zg(p,x):
 with gzip.GzipFile(str(p),'wb',mtime=0) as f:f.write(json.dumps(x,separators=(',',':')).encode())
def scaffold(mol):return MurckoScaffold.MurckoScaffoldSmiles(mol=mol) or 'ACYCLIC'
def bucket(s):return int(h('SPECTRE173_SC_INTENSITY_V1|'+s),16)%4

def exclusions():
 denied=set();sc=set();cand=set()
 native=read(BASE/'spectre171/translate/pairs.json')['pairs']
 for rr in [native,read(CONF/'supplemental_train.json.gz'),read(CONF/'supplemental_dev.json.gz')]:
  for r in rr:
   denied.update([r['key'],r['source_key'][:14]]);sc.add(r['scaffold'])
 cp=CONF/'custody/confirmation/provenance.json'
 assert sha(cp)==read(CONF/'selection.json')['partitions']['confirmation']['files']['provenance']
 for r in read(cp):denied.update([r['raw'],r['normalized']]);sc.add(r['scaffold'])
 with np.load(BASE/'spectre168/wide/bank.npz') as z:bank=set(z['keys']);denied.update(bank)
 for r in pq.read_table(BASE/'spectre163/work/measured.parquet',columns=['key','keys','sm']).to_pylist():
  if r['key'] in bank:
   denied.update(r['keys']);mol=Chem.MolFromSmiles(r['sm'])
   if mol:sc.add(scaffold(mol))
 for panel in PANELS:
  meta=read(panel/'split.json')
  for r in read(panel/meta.get('private_answers','answers.json')).values():
   denied.add(r['key']);denied.update(r.get('raw_keys',[]))
   for sm in r['smiles']:
    m=Chem.MolFromSmiles(sm)
    if m:denied.add(Chem.MolToInchiKey(m)[:14]);sc.add(scaffold(m))
 for rel,digest in read(CONF/'supplement_receipt.json')['all_disclosed_source_manifests'].items():
  p=BASE/rel;assert sha(p)==digest
  if p.name=='training_keys.txt':denied.update(p.read_text().splitlines())
  if p.name=='calibration_candidate_keys.txt':cand.update(p.read_text().splitlines())
  if p.name=='comparisons.json.gz':
   for d in read(p):cand.update(d['keys'])
  if p.name=='manifest.json':
   for f in p.parent.glob('*.npz'):
    with np.load(f) as z:cand.update(z['key'])
 return denied,sc,cand
def all_eligible():
 from translate171 import program_name,instrument_name,safe_peaks,consensus
 may=set((BASE/'spectre166/external/keys_20436851.txt').read_text().splitlines());blocked,sc,cand=exclusions()
 candidates={};counts=Counter();seen_full=set()
 with gzip.open(SRC,'rb') as f:
  for line in f:
   if b'"adduct":"[M-H2O+H]+"' not in line:continue
   mat=RX.search(line);key=mat[1].decode() if mat else ''
   if key not in may or key in blocked:continue
   v=json.loads(line[:line.index(b',"mzs":')]+b'}');full=v['inchikey']
   if full in seen_full:continue
   seen_full.add(full)
   m=Chem.MolFromSmiles(v['smiles'])
   if not m or Chem.MolToInchiKey(m)!=full:continue
   normalized=identity(v['smiles'])[0];s=scaffold(m);b=bucket(s)
   if normalized in blocked or b not in (0,1):continue
   counts['unique_full_after_may_bucket_and_identity']+=1
   if s in sc:
    counts['scaffold_excluded']+=1;continue
   candidates[full]=(key,normalized,s,'E' if key in cand or normalized in cand else 'S')
 print('metadata preliminary',len(candidates),Counter(x[3] for x in candidates.values()),flush=True)
 picks={k[:14] for k in candidates}
 rawrows=defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
 with gzip.open(SRC,'rb') as f:
  for line in f:
   if b'"adduct":"[M-H2O+H]+"' not in line and b'"adduct":"[M+H]+"' not in line:continue
   mat=RX.search(line)
   if not mat or mat[1].decode() not in picks:continue
   v=json.loads(line);full=v['inchikey']
   if full not in candidates:continue
   prog=program_name(v['collision_energies']);inst=instrument_name(v['instrument']);ad=v['adduct']
   if inst!='BRUKER TIMSTOF PRO 2' or v['charge']!='1+' or v['ionmode'].upper()!='ESI POSITIVE' or prog not in ('20','40','60','20|40|60'):continue
   p=float(v['pepmass']);m,w=safe_peaks(v['mzs'],v['intensities'],p)
   if len(m)<2:continue
   rawrows[full][prog][ad].append(dict(title=v['title'],p=p,m=m.tolist(),w=w.tolist(),raw=[list(map(float,v['mzs'])),list(map(float,v['intensities']))]))
 result=[]
 for full,pg in sorted(rawrows.items()):
  key,normalized,s,st=candidates[full];programs={}
  for prog,ions in pg.items():
   views={}
   for ion,acqs in ions.items():
    if len(acqs)>1 and ion==WET:continue
    m,w=consensus([v['m'] for v in acqs],[v['w'] for v in acqs]);p=float(np.median([v['p'] for v in acqs]))
    views[ion]=dict(prec=p,mz=m.tolist(),h=w.tolist(),titles=[v['title'] for v in acqs],raw=acqs[0]['raw'] if ion==WET else None,
                    per_scan=[(a['p'],a['m'],a['w']) for a in acqs])
   programs[prog]=views
  eligible={}
  for prog,ions in programs.items():
   if WET not in ions or INTACT not in ions:continue
   wp=ions[WET]['prec'];dp=ions[INTACT]['prec']
   if abs(dp-wp-H2O)>.018:continue
   alt=[k for k,v in programs.items() if k!=prog and INTACT in v and abs(v[INTACT]['prec']-wp-H2O)<=.018]
   if alt:eligible[prog]=alt
  if eligible:
   target=min(eligible,key=lambda k:h('SPECTRE175 target|'+normalized+'|'+k))
   result.append(dict(full=full,raw=key,key=normalized,scaffold=s,stratum=st,target=target,alt=eligible[target],programs=programs))
 print('initial target count',Counter(r['stratum'] for r in result),flush=True)
 save(HERE/'eligibility_stage.json',dict(may_keys=len(may),blocked_identity=len(blocked),blocked_scaffolds=len(sc),candidate_only_keys=len(cand),
   metadata_counters=dict(counts),raw_candidate_keys=dict(Counter(v[-1] for v in candidates.values())),
   before_duplicate_check=dict(Counter(r['stratum'] for r in result)),selection_protocol_sha=sha(HERE/'protocol.md')))
 return result
if __name__=='__main__':
 RDLogger.DisableLog('rdApp.*');out=all_eligible();zg(HERE/'screened.json.gz',out)
