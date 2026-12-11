"""Build the user-facing incremental competition bundle from the verified public artifacts."""
import hashlib,json
from pathlib import Path
from zipfile import ZIP_DEFLATED,ZIP_STORED,ZipFile,ZipInfo
HERE=Path(__file__).resolve().parent
def main():
    required=['README.md','SPECTRE_R168_CASMI26.ipynb','SPECTRE_R168_runtime.zip','contents.json','catalog_equivalence.json','equations.json','weights.json','component_replay.json']
    if (HERE/'raw_notebook.json').exists():required.append('raw_notebook.json')
    tmp=HERE/'release.tmp'
    with ZipFile(tmp,'w') as z:
        for n in required:
            item=ZipInfo(n,(2026,1,1,0,0,0))
            item.compress_type=ZIP_STORED if n.endswith('.zip') else ZIP_DEFLATED
            z.writestr(item,(HERE/n).read_bytes())
    final=HERE/'SPECTRE_R168_Kaggle_patch.zip';tmp.replace(final)
    info=dict(bytes=final.stat().st_size,sha256=hashlib.sha256(final.read_bytes()).hexdigest(),files=required)
    (HERE/'release.json').write_text(json.dumps(info,indent=2)+'\n')
    print(info,flush=True)
if __name__=='__main__':main()
