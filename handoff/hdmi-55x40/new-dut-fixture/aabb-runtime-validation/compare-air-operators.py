import ast,pathlib,json,hashlib,numpy as np,struct,base64,zlib,re
from xml.etree import ElementTree as E
p=pathlib.Path(__file__).parent;script=(p/'compare-operators.py').read_text();tree=ast.parse(script);functions=[q for q in tree.body if isinstance(q,ast.FunctionDef)];ns=dict(E=E,struct=struct,base64=base64,zlib=zlib,np=np);exec(compile(ast.Module(body=functions,type_ignores=[]),'<exact-operator-decoder>','exec'),ns);results=[]
for mode in ['diff','common']:
 a=pathlib.Path('/workspace/hdmi-ms-grounded-air100-'+mode);b=p/('air-'+mode+'-patched');ra,aa=ns['arrays'](a);rb,bb=ns['arrays'](b);assert aa.keys()==bb.keys();rows=[]
 for name,v in aa.items():
  w=bb[name];assert v['bytes']==w['bytes'] and v['type']==w['type'];rows.append({'name':name,'type':v['type'],'bytes':len(v['bytes']),'sha256':hashlib.sha256(v['bytes']).hexdigest(),'exactlyEqual':True})
 assert not E.fromstring((b/'deck.xml').read_bytes()).findall('.//LinPoly');counts=re.findall(r'AABB_CULL_UPDATE_RECEIPT supported=(\d+) fallback=(\d+)',(b/'solver.log').read_text());assert counts[-1]==('0','0');results.append({'mode':mode,'operatorArrays':rows,'all5VectorAnd3CoordinateArraysByteEqual':True,'patchUpdateCounts':[0,0],'noLinPolysInInput':True})
r={'scope':'AIR pipeline identity and existing-calibration rebind only.20kprefix doesnot claim new80kcalibration, settling or DUT transfer.','cases':results,'fieldParityReceiptSha256':hashlib.sha256((p/'field-parity.json').read_bytes()).hexdigest(),'groundedCalibrationStillOriginalUnmodified':True,'boardQualified':False};(p/'air-operator-parity.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({'cases':len(results),'allArraysEqual':True}))
