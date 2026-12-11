"""Check exact-loss graphs, inactive-score identity, per-case alignment and sealed rankings."""
import numpy as np
from rdkit import Chem
from rdkit.Chem import rdMolDescriptors
from rdkit import RDLogger
from common162 import read,sha
from hydration import HERE,H2O,single_loss,products,features,NAMES

def validate():
    examples={'CC(O)C':'C=CC','CC(=O)N':'CC#N','NCCCC(=O)O':'O=C1CCCN1'}
    for parent,expected in examples.items():
        forms=single_loss(parent)
        assert expected in forms
    for s in [*examples,'CC(O)C(O)C','CCC','c1ccccc1','O=C(O)CCCO']:
        parent=Chem.MolFromSmiles(s)
        for n in (1,2):
            for child in products(s,n):
                m=Chem.MolFromSmiles(child)
                assert len(Chem.GetMolFrags(m))==1
                assert Chem.GetFormalCharge(m)==Chem.GetFormalCharge(parent)
                assert abs(rdMolDescriptors.CalcExactMolWt(parent)-rdMolDescriptors.CalcExactMolWt(m)-n*H2O)<1e-5
    assert not single_loss('c1ccccc1')
    assert not features([],list(examples)).any()
    count=0
    for ext in ('','augmented'):
        for panel in ['AP','AQ','AR']:
            folder=HERE/'features'/ext/panel;receipt=read(folder/'manifest.json')
            assert len(receipt['features'])==48
            for filename,h in receipt['features'].items():
                assert sha(folder/filename)==h
                with np.load(folder/filename) as f,np.load(HERE.parent/'pools'/ext/panel/filename) as z:
                    assert np.array_equal(f['sm'],z['sm'])
                    assert np.array_equal(f['names'],NAMES)
                    assert f['x'].shape==(len(z['sm']),len(NAMES)) and np.isfinite(f['x']).all()
                count+=1
            op=HERE/'orders'/ext/panel;lock=read(op/'lock.json')
            assert all(sha(op/(a+'.csv'))==h for a,h in lock['rankings'].items())
    for panel in ['AP','AQ','AR']:
        pp=HERE/'paired'/panel;receipt=read(pp/'lock.json')
        assert receipt['fitted']==sha(HERE/'paired_model.npz')
        assert all(sha(pp/(a+'.csv'))==h for a,h in receipt['outputs'].items())
    print('Validated mass/charge, inactive cases,',count,'matrix alignments, all graph and paired ranking locks.',flush=True)

if __name__=='__main__':
    RDLogger.DisableLog('rdApp.*');validate()
