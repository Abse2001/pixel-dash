from pathlib import Path
import ast,json,sys,os,time,resource,hashlib
resource.setrlimit(resource.RLIMIT_AS,(3*2**30,3*2**30))
P=Path(__file__).parent
import field2d
s=Path('/workspace/hdmi-wholeboard-si/configure.py').read_text();tree=ast.parse(s);assign=next(n for n in tree.body if isinstance(n,ast.Assign)and any(isinstance(x,ast.Attribute)and x.attr=='STACK'for x in n.targets));field2d.STACK=eval(compile(ast.Expression(assign.value),'<frozen-stack>','eval'),{'__builtins__':{},'dict':dict})
# Private cache only. Finite budget representative cells, symmetric equal-width approximation.
start=time.monotonic();cells=[]
for layer in ['top','inner1','inner2','inner3','inner4','bottom']:
 t=time.monotonic();p=field2d.pair(layer,.12,.15);assert 0<=p['kb']<.5 and abs(p['kf_s_per_m'])<1e-7
 cells.append({'layer':layer,'widthMm':.12,'gapMm':.15,'coefficients':p,'wallSeconds':time.monotonic()-t});(P/'pair-cells.json').write_text(json.dumps({'actualNominalStack':field2d.STACK,'freshPrivateSolve':True,'cells':cells,'wallSeconds':time.monotonic()-start},indent=2)+'\n');print(layer,p['kb'],p['kf_s_per_m'],flush=True)
