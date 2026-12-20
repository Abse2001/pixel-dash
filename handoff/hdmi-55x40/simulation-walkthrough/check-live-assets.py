from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import urllib.request,hashlib,json,time,argparse
p=argparse.ArgumentParser();p.add_argument('--web',type=Path,required=True);p.add_argument('--url',required=True);p.add_argument('--commit',required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args();m=json.load(open(a.web/'site-build-manifest.json'));files=dict(m['files']);mf=a.web/'site-build-manifest.json';files['site-build-manifest.json']={'bytes':mf.stat().st_size,'sha256':hashlib.sha256(mf.read_bytes()).hexdigest()};start=time.monotonic()
def check(row):
 name,expected=row
 with urllib.request.urlopen(a.url.rstrip('/')+'/'+name,timeout=45) as r:b=r.read();url=r.url;status=r.status
 sha=hashlib.sha256(b).hexdigest();assert sha==expected['sha256'] and len(b)==expected['bytes'],name
 return {'path':name,'status':status,'bytes':len(b),'sha256':sha,'url':url}
with ThreadPoolExecutor(max_workers=6) as pool:rows=list(pool.map(check,files.items()))
report={'passed':True,'sourceSiteCommit':a.commit,'checkedAssets':len(rows),'allLiveBytesEqualStaged':True,'elapsedSeconds':time.monotonic()-start,'assets':rows};a.out.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='assets'}))
