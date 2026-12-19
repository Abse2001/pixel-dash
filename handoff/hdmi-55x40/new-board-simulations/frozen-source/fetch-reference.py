import urllib.request,json,pathlib,hashlib
p=pathlib.Path('/workspace/hdmi-ms-new-sims');repo='Abse2001/rk3566-lpddr4-module';ref='experiment/all-via-clearance-020'
def get(u):return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'HDMI-readonly-reference-review'}),timeout=30).read()
c=json.loads(get('https://api.github.com/repos/'+repo+'/commits/'+ref));sha=c['sha'];tree=json.loads(get('https://api.github.com/repos/'+repo+'/git/trees/'+sha+'?recursive=1'));prefix='research/all-via-020-experiment/fullsim/';rows=[]
for r in tree['tree']:
 if r['type']!='blob' or not r['path'].startswith(prefix):continue
 rel=r['path'][len(prefix):]
 if r.get('size',0)>250000 or not rel.endswith(('.py','.md','.js','.html')) or rel.startswith(('results/','locks/')):continue
 b=get('https://raw.githubusercontent.com/'+repo+'/'+sha+'/'+r['path']);f=p/'reference'/rel;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b);rows.append({'path':rel,'gitBlob':r['sha'],'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b)})
(p/'reference-pin.json').write_text(json.dumps({'repo':repo,'requestedRef':ref,'commit':sha,'prefix':prefix,'files':rows,'solvesExecuted':False},indent=2)+'\n');print(sha);print('\n'.join(v['path'] for v in rows))
