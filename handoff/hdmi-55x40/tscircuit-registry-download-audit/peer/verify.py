"""Fail-closed semantic fabrication parity, no writes outside own output.
Usage: python verify.py ACTUAL.zip [--layer-map map.json] [--out receipt.json]
Layer-map maps actual ZIP member path -> checked basename explicitly.
"""
from pathlib import Path
import argparse,zipfile,json,hashlib,csv,io,collections,dataclasses,re,ast,warnings,math,copy
from decimal import Decimal
from gerbonara import GerberFile,ExcellonFile
from gerbonara.utils import MM
P=Path(__file__).parent;R=Path('/workspace/hdmi-baseline/handoff/hdmi-55x40/prototype-order');B=R/'single-board';H=lambda x:hashlib.sha256(x).hexdigest()
assert H((B/'MS7210-CM4-55x40-gerbers.zip').read_bytes())=='a0a65c216457c2ce3473b92ef41d4f0a3d0aa509afc3e2fa7924b20cb08b4c0a'
assert H((B/'BOM.csv').read_bytes())=='8cb77f7af9a9923390ce893455de69203a249a5d26a789eace604c856dcf7ce0'
assert H((B/'CPL.csv').read_bytes())=='ec2708abbc1ae9bd90a39f082cef1db6c0799429355874efed88fdfa6a195de3'
a=argparse.ArgumentParser();a.add_argument('actual',type=Path);a.add_argument('--layer-map',type=Path);a.add_argument('--out',type=Path,default=P/'parity.json');args=a.parse_args();mapping=json.load(open(args.layer_map))if args.layer_map else{};errors=[];layers=[]
normalizer=Path('/workspace/hdmi-baseline/handoff/hdmi-55x40/exact-recovery/tools/audit-cam-lr.py');tree=ast.parse(normalizer.read_bytes());fn=next(x for x in tree.body if isinstance(x,ast.FunctionDef)and x.name=='normalize');ns={'re':re,'events':[]};exec(compile(ast.Module(body=[fn],type_ignores=[]),str(normalizer),'exec'),ns)
def clean(x):
 if isinstance(x,float):
  assert math.isfinite(x);v=round(x,9);return 0. if v==0 else v
 if isinstance(x,dict):return{k:clean(v)for k,v in x.items()}
 if isinstance(x,(list,tuple)):return[clean(v)for v in x]
 return x
# Orderedexpandedprimitives retain dark/clear ordering, holes, regionoutlines andapertures.
def physical(data,drill):
 text=data.decode('utf-8-sig');warningsSeen=[]
 with warnings.catch_warnings(record=True)as ws:
  warnings.simplefilter('always');f=ExcellonFile.from_string(text)if drill else GerberFile.from_string(ns['normalize'](text))
  for w in ws:
   if 'G90 header statement found after end of header'not in str(w.message):raise ValueError('Unsupported parser warning: '+str(w.message))
   warningsSeen.append(str(w.message))
 out=[]
 for ob in f.objects:
  obj=copy.deepcopy(ob)
  if obj.unit!=MM:obj.convert_to(MM)
  for p in obj.to_primitives():out.append([type(p).__name__,clean(dataclasses.asdict(p))])
 return out,warningsSeen

def rows(data):return list(csv.DictReader(io.StringIO(data.decode('utf-8-sig'))))
def bom(data):
 out={}
 for r in rows(data):
  # Explicit supportedheaderaliases only; no inferredMPN/supplier replacements.
  refs=r.get('Designator',r.get('designator',''));mpn=r.get('Comment',r.get('MPN',r.get('Manufacturer Part Number')));lcsc=r.get('LCSC Part #',r.get('JLCPCB Part #',r.get('LCSC Part Number',r.get('LCSC'))));fp=r.get('Footprint',r.get('Package'))
  assert refs and mpn and lcsc and fp,('Unsupported BOM headers/missingfield',list(r))
  for ref in refs.split(','):
   ref=ref.strip();assert ref not in out;out[ref]=(mpn.strip(),lcsc.strip(),fp.strip())
 return out

def cpl(data):
 out={}
 for r in rows(data):
  ref=r.get('Designator',r.get('designator'));assert ref and ref not in out
  def number(names):
   key=next(n for n in names if n in r);x=Decimal(re.sub(r'\s*mm\s*$','',r[key]).strip());assert x.is_finite();return x
  side=r.get('Layer',r.get('Side')).strip().lower();assert side in ['top','bottom'];out[ref]=(number(['Mid X','X','Center X']),number(['Mid Y','Y','Center Y']),side,(number(['Rotation','rotation'])%360+360)%360)
 return out
with zipfile.ZipFile(args.actual)as az,zipfile.ZipFile(B/'MS7210-CM4-55x40-gerbers.zip')as bz:
 assert az.testzip()is None;members=[n for n in az.namelist()if not n.endswith('/')];assert len(members)==len(set(members));m={}
 for n in members:
  name=mapping.get(n,Path(n).name)
  if name.lower().endswith(('.gbr','.drl','.ger','.gbl','.gtl','.gko')):
   if name in ['F_Fab.gbr','B_Fab.gbr']:errors.append('OptionalFabpresent: explicitseparatedrawingremoval required '+n);continue
   assert name not in m,('Duplicate physical layer',name);m[name]=n
 unknown=[n for n in members if n not in set(m.values())and Path(n).name.lower()not in {'bom.csv','cpl.csv','pick_and_place.csv','readme.md','readme.txt'}];
 if unknown:errors.append({'unsupportedExtraMembers':unknown})
 expected=set(bz.namelist());
 if set(m)!=expected:errors.append({'physicalMemberSetMismatch':{'missing':sorted(expected-set(m)),'extra':sorted(set(m)-expected)}})
 for n in sorted(expected&set(m)):
  want=bz.read(n);actual=az.read(m[n]);same=want==actual
  if same:layers.append({'name':n,'byteExact':True,'physicalEqual':True});continue
  try:
   x,xw=physical(want,n.endswith('.drl'));y,yw=physical(actual,n.endswith('.drl'));equal=x==y
   # Draw-orderchanges not silentlyaccepted, evenif a multiset happenstomatch.
   if not equal:errors.append({'physicalMismatch':n,'expectedPrimitiveCount':len(x),'actualPrimitiveCount':len(y)})
   layers.append({'name':n,'byteExact':False,'physicalEqual':equal,'expectedPrimitiveCount':len(x),'actualPrimitiveCount':len(y),'expectedWarnings':xw,'actualWarnings':yw,'orderedPrimitiveSha256':H(json.dumps(y,sort_keys=True).encode()),'comparisonPrecisionMm':1e-9})
  except Exception as e:errors.append({'physicalParseFailure':n,'reason':str(e)})
 def pick(names):
  choices=[n for n in members if Path(n).name.lower()in names];assert len(choices)==1,('Ambiguous/missingCSV',names,choices);return az.read(choices[0])
 for label,fn,actual,expecteddata in [('BOM',bom,pick({'bom.csv'}),(B/'BOM.csv').read_bytes()),('CPL',cpl,pick({'cpl.csv','pick_and_place.csv'}),(B/'CPL.csv').read_bytes())]:
  try:
   x=fn(expecteddata);y=fn(actual);assert len(x)==265;missing=sorted(x.keys()-y.keys());extra=sorted(y.keys()-x.keys());delta={k:{'expected':[str(v)for v in x[k]],'actual':[str(v)for v in y[k]]}for k in x.keys()&y.keys()if x[k]!=y[k]}
   if missing or extra or delta:errors.append({label:{'missing':missing,'extra':extra,'differences':delta}})
  except Exception as e:errors.append({label+'ParseFailure':str(e)})
r={'passed':not errors,'actualZipSha256':H(args.actual.read_bytes()),'checkedGerberZipSha256':H((B/'MS7210-CM4-55x40-gerbers.zip').read_bytes()),'checkedBomSha256':H((B/'BOM.csv').read_bytes()),'checkedCplSha256':H((B/'CPL.csv').read_bytes()),'layers':layers,'errors':errors,'policies':['No translation/reflection/rotation of physicalCAM allowed.','Gerberorderedexpandedprimitives retainpolarity/order; drillsincludegeometry/routing. PhysicalparserMMprecision1nm.','BOM265exactMPN/LCSC/package identities inclTPS65217DRSLT/C544571overlay; no nativeR substitution.','CPL265exactdecimalcenters/sides/supplierangles(mod360); no rounding/tolerance waiver.','Only explicitCSVheaderaliases and rowordering/grouping ignored. Unknownlayers/headerfields fail.','Byteexactphysicalfiles proveallcommands/apertures; nonbyte comparisons expandusedphysicalprimitives, unuseddeclarationsnotphysicalfeatures.'],'normalizerSha256':H(normalizer.read_bytes()),'verifierSha256':H(Path(__file__).read_bytes())};args.out.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({'passed':r['passed'],'errors':len(errors),'sha256':H(args.out.read_bytes())}));raise SystemExit(0 if r['passed']else 1)
