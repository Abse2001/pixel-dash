from pathlib import Path
import ast,re,dataclasses,json,hashlib,collections,copy,zipfile,warnings,math
from gerbonara import GerberFile,ExcellonFile
from gerbonara.utils import MM
P=Path(__file__).parent;R=Path('/workspace/hdmi-baseline/handoff/hdmi-55x40');n=R/'exact-recovery/tools/audit-cam-lr.py';fn=next(x for x in ast.parse(n.read_bytes()).body if isinstance(x,ast.FunctionDef)and x.name=='normalize');ns={'re':re,'events':[]};exec(compile(ast.Module(body=[fn],type_ignores=[]),str(n),'exec'),ns)
# Same parser/1nm scalar normalization, alternate order-independent check ONLY
# admitted when every expanded primitive is dark (union order has no effect).
v=ast.parse((P/'verify.py').read_bytes());exec(compile(ast.Module(body=[x for x in v.body if isinstance(x,ast.FunctionDef)and x.name in ['clean','physical']],type_ignores=[]),str(P/'verify.py'),'exec'))
base=R/'prototype-order/single-board/MS7210-CM4-55x40-gerbers.zip';actual=Path('/opt/codex/downloads/fb0d23c8-1f3a-4131-92cc-65aa1a5fab72/9221edf8-1115-4784-a129-4236cd67c3e0');out=[]
with zipfile.ZipFile(base)as bz,zipfile.ZipFile(actual)as az:
 for name in bz.namelist():
  a,_=physical(bz.read(name),name.endswith('.drl'));b,_=physical(az.read('gerber/'+name),name.endswith('.drl'));counter=lambda q:collections.Counter(json.dumps(v,sort_keys=True,separators=(',',':'))for v in q);ca,cb=counter(a),counter(b);dark=all(v[1].get('polarity_dark',True)for v in a+b);eq=ca==cb;dels=list((ca-cb).items());adds=list((cb-ca).items());r={'layer':name,'orderedEqual':a==b,'primitiveMultisetEqual':eq,'allDarkUnionOrderIndependent':dark,'physicalEquivalenceProved':a==b or(eq and dark),'oldCount':len(a),'newCount':len(b),'oldClasses':dict(collections.Counter(v[0]for v in a)),'newClasses':dict(collections.Counter(v[0]for v in b)),'removedExamples':dels[:3],'addedExamples':adds[:3],'removedPrimitiveMultiplicity':sum((ca-cb).values()),'addedPrimitiveMultiplicity':sum((cb-ca).values())};out.append(r);(P/'physical-arbitration.json').write_text(json.dumps(out,indent=2)+'\n');print(name,r['physicalEquivalenceProved'],r['removedPrimitiveMultiplicity'],r['addedPrimitiveMultiplicity'],flush=True)
