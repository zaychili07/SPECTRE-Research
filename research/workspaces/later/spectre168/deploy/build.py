"""Package only the functions and weights reached by the selected Kaggle computation."""
import ast
import hashlib
import io
import json
import numpy as np
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()
def extracted(path,header,names):
    source=(ROOT/path).read_text()
    parts=source.splitlines(keepends=True)
    nodes={a.name:a for a in ast.parse(source).body if isinstance(a,(ast.FunctionDef,ast.ClassDef))}
    for name in names:
        a=nodes[name]
        start=min([a.lineno,*[d.lineno for d in a.decorator_list]])-1
        header+='\n'+''.join(parts[start:a.end_lineno])+'\n'
    return header.encode()
def external_files():
    required=['spectre167/projection/model0.npz','spectre167/projection/model1.npz','spectre168/contrast/contrast168.py',
              'spectre168/contrast/evidence.so','spectre168/wide/near.so','spectre168/wide/bank.npz',
              'spectre168/wide/neighbor.py','spectre168/calibration/model.npz','spectre168/deploy/infer.py']
    data={p:(ROOT/p).read_bytes() for p in required}
    # Keep the weights used by the selected route and strip historical donor identities.
    for path,fields in [('spectre168/wide/bank.npz',('fp','group','ad','prec','energy','mz','wt')),
                        ('spectre168/calibration/model.npz',('all_examples',))]:
        stream=io.BytesIO()
        with np.load(io.BytesIO(data[path]),allow_pickle=False) as original:
            np.savez_compressed(stream,**{k:original[k] for k in fields})
        data[path]=stream.getvalue()
    def add(path,head,fns):
        data[path]=extracted(path,head,fns.split())
    add('spectre167/rescue/run.py', '''import numpy as np
from importlib.util import module_from_spec,spec_from_file_location
from pathlib import Path
from feature import MASS
from positive_kernel import model,prepare,kernel
from public154 import mass_offsets
ROOT=Path(__file__).resolve().parent
BASE=ROOT.parents[1]
CAT=BASE/'spectre148/work/catalog'
pp=spec_from_file_location('forward_rescue',BASE/'spectre166/forward/model.py')
fwd=module_from_spec(pp);pp.loader.exec_module(fwd)
BYTE=np.unpackbits(np.arange(256,dtype='u1')[:,None],axis=1,bitorder='little').astype('f4')
''','query bit_score ranked')
    add('spectre167/projection/fit.py', '''from pathlib import Path
import numpy as np
import run as rt
ROOT=Path(__file__).resolve().parent
fwd=rt.fwd
''','query_y')
    add('spectre167/projection/predict.py', '''from functools import lru_cache
import numpy as np
import run as rt
from fit import ROOT, fwd, query_y
from spectra156 import prepare as prepare_observation
''','learned projection standard score_all')
    add('spectre168/wide/reference.py', '''from pathlib import Path
import numpy as np
from feature import MASS
HERE=Path(__file__).resolve().parent
ADDUCTS=tuple(MASS)
LIMIT=40
''','peaks')
    add('spectre168/wide/score.py', '''from functools import lru_cache
import numpy as np
from common162 import identity
from spectra156 import structure
from public154 import mass_offsets
import run as rt
from predict import projection
from neighbor import evidence
from feature import MASS
CONFIGS={'baseline':(0.,0),'head035':(.35,0),'head070':(.70,0),'select035':(.35,3),'select070':(.70,3),'limited':(.70,1)}
''','chemistry scaler direct_arrays masserr orders all_ranks score_case')
    add('spectre168/pools/build.py', '''from itertools import zip_longest
import numpy as np
from common162 import identity
N_NATIVE=65
CORE=224
LIMIT=280
ROUTES=('forward_mass','blend','forward')
''','sorted_decode compact_case')
    add('spectre168/pools/augment.py', '''from itertools import zip_longest
import numpy as np
from common162 import identity
from build import LIMIT,ROUTES,sorted_decode
''','augment_case')
    data['spectre168/deploy/chemical.py']=extracted('spectre168/calibration/chemical.py', '''import numpy as np
from scipy.stats import rankdata
PHYSICAL_WATER=[3,4,5,7,8]
''', ['ranks','design'])
    data['spectre168/deploy/vertex.py']=extracted('spectre168/ranker/vertex.py','import numpy as np\n',['probability','log_prior','full_scores','order'])
    policy=(ROOT/'spectre168/ranker/policy.json').read_bytes()
    original=json.loads(policy)
    settings=dict(water=original['water'],other=original['other'],policy_sha256=sha(policy),
                  admission_sha256=sha((ROOT/'spectre168/wide/admission_policy.json').read_bytes()),
                  reference_weights_sha256=sha(data['spectre168/calibration/model.npz']))
    data['spectre168/deploy/selected.json']=(json.dumps(settings,sort_keys=True,indent=2)+'\n').encode()
    return data

def notebook(codehash):
    book=json.loads((ROOT/'spectre167/deploy/SPECTRE_R167_CASMI26.ipynb').read_bytes())
    src="""from hashlib import sha256
from zipfile import ZipFile
bundles = list(inputs.rglob('SPECTRE_R168_runtime.zip'))
if len(bundles) != 1:
    raise RuntimeError('Attach SPECTRE_R168_runtime.zip as a dataset file.')
bundle = bundles[0]
with bundle.open('rb') as f:
    if sha256(f.read()).hexdigest() != '$CHECKSUM':
        raise RuntimeError('Unexpected R168 runtime checksum')
with ZipFile(bundle) as z:
    for path in z.namelist():
        rel = Path(path)
        if rel.is_absolute() or '..' in rel.parts or rel.parts[0] not in {'spectre167', 'spectre168'}:
            raise ValueError('Invalid R168 runtime path')
        dest = local / rel
        if dest.exists():
            raise ValueError('R168 overlay collision at ' + str(rel))
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(z.read(path))
r168_paths = ['spectre168/wide','spectre168/pools','spectre168/contrast','spectre167/projection','spectre167/rescue',
              'spectre166/retrieval','spectre165/positive','spectre165/prospective','spectre159/fresh','spectre156/src',
              'spectre155/src','spectre154/src','spectre153/src','spectre152/src','spectre151/src','spectre150/src',
              'spectre149/src','spectre148/src','spectre148/kit','spectre148/prior147/reference','spectre162','spectre163']
r168_env = env.copy()
r168_env['PYTHONPATH'] = os.pathsep.join([str(local / d) for d in r168_paths] + [str(deps)])
r168_env['MKL_NUM_THREADS'] = '1'
r167 = run / 'r167.csv'
(working / 'submission.csv').replace(r167)
subprocess.run([sys.executable, str(local / 'spectre168/deploy/infer.py'), '--test', str(tests[0]),
                '--work', str(run / 'query'), '--r167', str(r167), '--out', str(working / 'submission.csv')],
               check=True, cwd=local, env=r168_env)
"""
    book['cells'].append({'cell_type':'code','execution_count':None,'metadata':{},'outputs':[],'source':src.replace('$CHECKSUM',codehash).splitlines(keepends=True)})
    return (json.dumps(book,indent=1)+'\n').encode()

def main():
    data=external_files()
    bundle=HERE/'SPECTRE_R168_runtime.zip'
    with ZipFile(bundle,'w') as out:
        for name,contents in sorted(data.items()):
            item=ZipInfo(name,date_time=(2026,1,1,0,0,0))
            item.compress_type=ZIP_DEFLATED;out.writestr(item,contents)
    h=sha(bundle.read_bytes())
    name=HERE/'SPECTRE_R168_CASMI26.ipynb';name.write_bytes(notebook(h))
    (HERE/'contents.json').write_text(json.dumps(dict(notebook=sha(name.read_bytes()),runtime=h,files={k:sha(v) for k,v in sorted(data.items())}),indent=2)+'\n')
    print(h,bundle.stat().st_size,len(data),flush=True)

if __name__=='__main__':main()
