import resource,pathlib,json,time
resource.setrlimit(resource.RLIMIT_AS,(8*2**30,8*2**30))
s=pathlib.Path('/workspace/hdmi-ms-fast-screen/cross-section.py').read_text();exec(s.split('rows=[]\nfor lane in')[0])
cases=json.loads(pathlib.Path('/workspace/hdmi-ms-fast-screen/cross-sections.json').read_text());out=[]
for c in cases['rows']:
 if c['lane'] not in ['TX1','TX2']:continue
 t=time.monotonic();v=solve(c,.0025);out.append({'lane':c['lane'],'solve':v,'wallSeconds':time.monotonic()-t});print(out[-1],flush=True)
 pathlib.Path('/workspace/hdmi-ms-fast-screen/refinement.json').write_text(json.dumps(out,indent=2)+'\n')
