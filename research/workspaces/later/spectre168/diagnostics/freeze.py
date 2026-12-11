"""Package post-grade mathematical limits with the registered methods and official outcomes."""
import hashlib
import json
import zipfile
from pathlib import Path

root=Path(__file__).resolve().parents[1]
read=lambda p:json.loads((root/p).read_text())
digest=lambda b:hashlib.sha256(b).hexdigest()
files=['eval/primary_registration.json','eval/secondary_registration.json','eval/R167_frozen_limits.json',
       'eval/archive_verification.json','eval/availability/source_mix.json','deliver/SPECTRE_R168_five_route_secondary_audit.json',
       'deploy/raw_notebook.json','ranker/policy.json','pools/broad/policy.json',
       'pools/broad/attribution.py','pools/broad/development_attribution.json',
       'pools/broad/neutral_prior.py','pools/broad/development_neutral_prior.json',
       'pools/broad/failure.py','pools/broad/development_failure.json','pools/broad/postgrade_as.py',
       'pools/broad/AS/postgrade_outsider_decomposition.json','eval/secondary_depth.py','eval/secondary/AS/depth_attribution.json',
       'diagnostics/limits.py','diagnostics/report.py','diagnostics/plot.py','diagnostics/freeze.py','deliver/SPECTRE_R168_rank_limits.png']
scores={}
for t in ['AR','AS','AT']:
    for owner,items in [('results',['scorecard.json','case_ranks.csv','mathematical_limits.json','stage_provenance.json']),
                        ('secondary',['scorecard.json','case_ranks.csv','versus_registered_primary.json'])]:
        files.extend(f'eval/{owner}/{t}/{item}' for item in items)
    a=read(f'eval/results/{t}/scorecard.json')['statistics']['all']['r168']
    b=read(f'eval/secondary/{t}/scorecard.json')['statistics']['all']
    scores[t]=dict(n=a['n'],parent=a['baseline'],registered_primary=a['primary'],wider_secondary=b['primary'],
                   primary_first=a['primary_top1'],secondary_first=b['primary_top1'],
                   primary_hits=a['primary_top25'],secondary_hits=b['primary_top25'],
                   primary_reachable=read(f'eval/results/{t}/mathematical_limits.json')['groups']['all']['reachable'],
                   secondary_reachable=b['broad_reachable'])
summary=dict(cohorts={'AR':'reopened', 'AS':'fresh qualifying primary','AT':'fresh supplementary original hash stratum'},
             submission_gate=.5,kaggle_submitted=False,submission_gate_passed=scores['AS']['registered_primary']>=.5,
             models=scores,confirmed_AS_limit='12 additional correct structures beyond the 280 candidates. Zero enter the wider top 25. Median rank 572.',
             hypothesis='Using development data, test a water-loss-conditioned deep-candidate-versus-cutoff likelihood on fixed retrieval pools. Count new hits and old firsts lost on an unused cohort.',
             source_sha256={f:digest((root/f).read_bytes()) for f in sorted(files)})
out=root/'deliver/SPECTRE_R168_frozen_limits_and_diagnostics.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
    z.writestr('R168_FROZEN_LIMITS.json',json.dumps(summary,sort_keys=True,indent=2)+'\n')
    for f in sorted(files):
        z.write(root/f,f)
with zipfile.ZipFile(out) as z:
    assert z.testzip() is None
    assert all(digest(z.read(s))==h for s,h in summary['source_sha256'].items())
print(out.name,out.stat().st_size,digest(out.read_bytes()))
