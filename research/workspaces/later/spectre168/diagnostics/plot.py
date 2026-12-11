"""Plot organizer-scored primary results and the additive fresh error decomposition."""
from pathlib import Path
import json

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
read=lambda p:json.loads(p.read_text())
dev=read(ROOT/'ranker/development.json')
reports={tag:read(ROOT/'eval/results'/tag/'scorecard.json')['statistics']['all']['r168'] for tag in ['AR','AS','AT']}
limits=read(ROOT/'eval/results/AS/mathematical_limits.json')['groups']
comparator=read(ROOT/'pools/broad/policy.json')
second={tag:read(ROOT/'eval/secondary'/tag/'scorecard.json')['statistics'] for tag in ['AR','AS','AT']}

fig,(left,right)=plt.subplots(1,2,figsize=(12,5.6),gridspec_kw={'width_ratios':[1,1]})
fig.subplots_adjust(top=.80,bottom=.23,left=.08,right=.965,wspace=.55)
fig.suptitle('SPECTRE  |  Ordinary Enveda ranking',x=.08,y=.965,ha='left',weight='bold',size=19)
fig.text(.08,.885,'R168 prospective evaluation  •  one ranked list per molecule',size=11,color='#454951')

tags=['AP','AQ','AR','AS','AT']
old=[dev['baseline'][t]['mrr'] if t in ['AP','AQ'] else reports[t]['baseline'] for t in tags]
new=[dev['selected'][t]['mrr'] if t in ['AP','AQ'] else reports[t]['primary'] for t in tags]
pos=np.arange(len(tags))
wide=[comparator['development_metrics'][t][comparator['chosen']]['mrr'] if t in ['AP','AQ'] else second[t]['all']['primary'] for t in tags]
left.bar(pos-.25,old,.23,color='#aeb8c6',label='R167')
left.bar(pos,new,.23,color='#066b76',label='R168 primary')
left.bar(pos+.25,wide,.23,color='#774f8c',label='Wider branch')
left.axhline(.5,lw=1.4,ls='--',color='#a53b3b',label='Submission gate (AS)')
left.set(xticks=pos,xticklabels=['AP\ndev','AQ\ndev','AR\nreopened','AS\nfresh','AT\nsuppl.'],ylabel='MRR@25',ylim=(0,max(.57,max(wide)+.065)))
left.set_title('Score by cohort',loc='left',weight='bold',fontsize=12)
left.legend(loc='upper left',bbox_to_anchor=(0,-.19),ncol=2,fontsize=8,frameon=False,borderaxespad=0)
segments=[limits['all']]
for group in ['all','water_loss','other']:
    s=second['AS'][group]
    hit=s['primary_top25']/s['n']
    segments.append(dict(mrr=s['primary'],loss_to_one=dict(
        rank_discount_within_top25=hit-s['primary'],reachable_but_outside_top25=s['broad_ceiling']-hit,
        outside_slate_and_output=1-s['broad_ceiling'])))
y=np.arange(len(segments));start=np.zeros(len(segments))
for label,field,color in [('Earned MRR','mrr','#066b76'),('Hit below first','rank_discount_within_top25','#71b3ae'),
                          ('Below rank 25','reachable_but_outside_top25','#f2c47b'),('Outside candidate set','outside_slate_and_output','#d38a77')]:
    vals=np.array([s['mrr'] if field=='mrr' else s['loss_to_one'][field] for s in segments])
    right.barh(y,vals,left=start,height=.55,label=label,color=color)
    start+=vals
right.set(yticks=y,yticklabels=['Primary, all 48','Wider, all 48','Wider, water loss (30)','Wider, other (18)'],xlim=(0,1),ylim=(3.65,-.65),xlabel='Share of maximum MRR@25')
right.set_title('Where the fresh AS score is lost',loc='left',weight='bold',fontsize=12)
right.xaxis.set_major_formatter(PercentFormatter(1,0));right.set_xticks([0,.25,.5,.75,1])
right.legend(loc='upper left',bbox_to_anchor=(-.1,-.18),ncol=2,fontsize=8,frameon=False,borderaxespad=0)
for ax in [left,right]:
    ax.spines[['top','right']].set_visible(False)
    ax.spines[['bottom','left']].set_color('#bbc5c8')
    ax.tick_params(colors='#37454b',labelsize=9)
dest=ROOT/'deliver/SPECTRE_R168_rank_limits.png'
fig.savefig(dest,dpi=170,bbox_inches='tight',pad_inches=.24)
plt.close(fig)
