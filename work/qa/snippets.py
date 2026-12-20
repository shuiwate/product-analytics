from pathlib import Path
import os,sys,json,csv,gzip,io,zipfile
b=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(b))
from edits import ex
d=json.loads((b/'chapters.json').read_text(encoding='utf-8'))
import pandas as pd
print(pd.__version__)
def run(i,loc,scope):
 path=b/'ref'/str(i)/loc
 os.chdir(path)
 print(i,path)
 exec(d[i-1]["code"],scope)
 exec(ex[i-1]["code"],scope)
exec(ex[0]['code'])
run(2,"",{})
run(6,"causal-inference-for-the-brave-and-true",{})
z=zipfile.ZipFile(next((b/'qa').glob('retentioneering*.whl')))
df=pd.read_csv(io.BytesIO(gzip.decompress(z.read('retentioneering/datasets/ecom.csv.gz'))), parse_dates=['timestamp'])
scope={'df':df}
exec(d[3]['code'].split('\n',2)[2],scope)
exec(ex[3]['code'],scope)
import tea_tasting as tt
import numpy as np
rng=np.random.default_rng(42)
data=pd.DataFrame({'variant':[0,1]*500,'posts_7d':rng.poisson(2.5,size=1000)})
data["qualified_7d"]=rng.binomial(data["posts_7d"],.7)
print('version',tt.__version__)
run(5,"",{"data":data})
