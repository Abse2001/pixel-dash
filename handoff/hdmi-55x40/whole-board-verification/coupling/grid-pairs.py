from pathlib import Path
import json,ast,resource,time,signal
resource.setrlimit(resource.RLIMIT_AS,(3*2**30,3*2**30));signal.alarm(240)
import field2d
P=Path(__file__).parent;s=Path('/workspace/hdmi-wholeboard-si/configure.py').read_text();a=next(n for n in ast.parse(s).body if isinstance(n,ast.Assign)and any(isinstance(x,ast.Attribute)and x.attr=='STACK'for x in n.targets));field2d.STACK=eval(compile(ast.Expression(a.value),'<nominal-stack>','eval'),{'__builtins__':{},'dict':dict});rows=[];start=time.monotonic()
for layer in field2d.STACK:
 for w in [.10,.15,.25]:
  for g in [.05,.15,.30,.50]:
   p=field2d.pair(layer,w,g);assert 0<=p['kb']<.5;rows.append({'layer':layer,'widthMm':w,'gapMm':g,'coefficients':p})
 (P/'pair-grid.json').write_text(json.dumps({'cells':rows,'nominalStack':field2d.STACK,'widthsMm':[.1,.15,.25],'gapsMm':[.05,.15,.3,.5],'privateCacheOnly':True,'wallSeconds':time.monotonic()-start},indent=2)+'\n');print(layer,len(rows),flush=True)
