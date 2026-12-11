"""Apply the frozen within-molecule water-to-intact shift to the complete neutral-mass CID window."""
import argparse
from functools import lru_cache
import numpy as np
from rdkit import RDLogger
from common162 import cases, read_orders, write_orders, sha, save, identity
from export import PANELS
from hydration import HERE
from paired import direction, fitted
from retrieval148 import PubCatalog, StructureReader
import run as rt
from predict import projection, standard

POLICIES=('incumbent','parent_head','mean_head','transfer_head','parent_admit','mean_admit','transfer_admit')
def mass_error(rows,masses):
    x=np.array([r['precursor_mz']-rt.MASS[a] for r in rows if (a:=str(r.get('adduct','')).upper()) in rt.MASS])
    if not len(x):return np.zeros(len(masses))
    return np.median(abs((masses[:,None]-x)/x*1e6),axis=1)
def catalog(pub,rows):
    spans=rt.mass_offsets(pub,rows)
    if not spans:return np.array([],int),np.array([])
    oo=np.unique(np.concatenate([np.arange(a,b) for a,b in spans]))
    ids,back=np.unique(pub.members[oo],return_inverse=True)
    masses=pub.mass[pub.ptr.searchsorted(oo,side='right')-1]
    err=np.full(len(ids),np.inf);np.minimum.at(err,back,mass_error(rows,masses))
    return ids,err

def apply_case(rows,head,slate,pub,reader,ids,fps):
    labels=list(POLICIES);outputs={a:list(head) for a in labels}
    water=[r for r in rows if r.get('adduct')=='[M-H2O+H]+']
    if not water:return outputs,{},np.zeros((len(slate),3),'f4')
    cids,err=catalog(pub,rows)
    if not len(cids):return outputs,{},np.zeros((len(slate),3),'f4')
    ix=ids.searchsorted(cids);assert ix.max()<len(ids) and np.array_equal(ids[ix],cids)
    mat=fps[ix];forward,rev,delta=projection(rows),rt.query(rows),direction(rows)
    pos=sum(r.get('ionization_mode','').lower() in ('pos','positive','+') for r in rows)
    # Preserve the frozen reverse model's averaging over available polarities and scans.
    frac=len(water)/max(1,pos)/(1+int(pos!=len(rows)))
    vectors=[rev,rev+frac*fitted()['bias'],rev+frac*delta]
    s_fp=np.asarray([rt.structure(s)[0][:128] for s in slate]);masses=np.asarray([rt.structure(s)[1] for s in slate])
    base=rt.bit_score(mat,forward); f0=(rt.bit_score(s_fp,forward)-np.median(base))/max(base.std(),1e-8)
    base=standard(base);ep=.25*np.log1p((err/6)**2);sp=.25*np.log1p((mass_error(rows,masses)/6)**2)
    resident={identity(s):s for s in head};hidx=[next(i for i,s in enumerate(slate) if s==target) for target in head]
    all_orders={};ranks=[]
    for label,v in zip(('parent','mean','transfer'),vectors):
        b=rt.bit_score(mat,v);s0=(rt.bit_score(s_fp,v)-np.median(b))/max(b.std(),1e-8)
        actual=.5*(base+standard(b))-ep;hs=.5*(f0+s0)-sp
        order=np.argsort(-actual,kind='stable');all_orders[label]=cids[order[:1000]]
        ranked=np.sort(actual)
        srank=1+len(actual)-np.searchsorted(ranked,hs,side='right');ranks.append(srank)
        exact_head=srank[hidx];head_prior=np.log(np.arange(1,len(head)+1))
        without=np.argsort(head_prior+.35*np.log(exact_head),kind='stable')
        outputs[label+'_head']=[head[int(i)] for i in without]
        outsiders=[];external=[];seen=set(resident);sample=order[:90]
        dec={int(i):reader.smiles(int(cids[i])) for i in sorted(sample,key=lambda i:int(cids[i]))}
        for n,i in enumerate(sample,1):
            s=dec[int(i)]
            if not s:continue
            k=identity(s)
            if not k or k in seen:continue
            outsiders.append(s);external.append(n);seen.add(k)
            if len(external)>=30:break
        value=np.r_[head_prior+.35*np.log(exact_head),np.log(50.)+.35*np.log(external)]
        cand=list(head)+outsiders;selection=[];admitted=0
        for i in np.argsort(value,kind='stable'):
            if i>=len(head):
                if admitted==3:continue
                admitted+=1
            selection.append(cand[int(i)])
            if len(selection)==25:break
        outputs[label+'_admit']=selection
    return outputs,all_orders,np.column_stack(ranks)

def run(panel):
    folder=PANELS[panel];root=HERE/'paired'/panel;root.mkdir(exist_ok=True,parents=True)
    data=cases(folder/'masked.parquet');baseline=HERE/'orders'/panel/'incumbent.csv';heads=read_orders(baseline)
    pub=PubCatalog(rt.CAT);reader=StructureReader(rt.CAT)
    ids=np.load(folder/'fp/ids.npy',mmap_mode='r');fps=np.load(folder/'fp/morgan.npy',mmap_mode='r')
    results={a:{} for a in POLICIES};n=0
    for c,rs in sorted(data.items()):
        with np.load(HERE.parent/'pools/augmented'/panel/(c+'.npz')) as f:slate=f['sm']
        outs,orders,ranks=apply_case(rs,heads[c],slate,pub,reader,ids,fps)
        np.savez_compressed(root/(c+'.npz'),ranks=ranks,sm=slate,**orders)
        for a,o in outs.items():results[a][c]=o
        n+=bool(orders)
    for a,o in results.items():write_orders(root/(a+'.csv'),o)
    save(root/'lock.json',dict(panel=panel,positive_water_queries=n,masked=sha(folder/'masked.parquet'),prior=sha(baseline),
                fitted=sha(HERE/'paired_model.npz'),code=sha(__file__),outputs={a:sha(root/(a+'.csv')) for a in POLICIES}))
    print(panel,n,'applicable positive water-loss groups',flush=True)

if __name__=='__main__':
    RDLogger.DisableLog('rdApp.*');p=argparse.ArgumentParser();p.add_argument('panel',choices=PANELS);run(p.parse_args().panel)
