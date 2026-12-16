#!/usr/bin/env python3
"""Compare typed native R/C/L nominals with retained catalogue facts, not physical tolerances."""
import argparse,csv,gzip,hashlib,json,math,re
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--native',type=Path,required=True);p.add_argument('--bom',type=Path,required=True);a=p.parse_args()
raw=a.native.read_bytes();raw=gzip.decompress(raw)if raw[:2]==b'\x1f\x8b'else raw
assert hashlib.sha256(raw).hexdigest()=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6'
assert hashlib.sha256(a.bom.read_bytes()).hexdigest()=='fde5bc230da9ff4c07848cad46c8a2231bfc7b4e3b187a34322d77c840529c33'
components={x['name']:x for x in json.loads(raw)if x.get('type')=='source_component'}
scale={'':1,'p':1e-12,'n':1e-9,'u':1e-6,'m':1e-3,'k':1e3,'K':1e3,'M':1e6,'G':1e9}
def number(x):
 if isinstance(x,(int,float))and not isinstance(x,bool):return float(x)
 x=x.replace('µ','u').replace('μ','u').replace('Ω','ohm').replace('Ω','ohm').replace(' ','')
 m=re.fullmatch(r'([0-9.]+(?:e[+-]?[0-9]+)?)([pnumkKMG]?)(?:ohm|F|H)?',x);assert m,x
 return float(m[1])*scale[m[2]]
rows=[];untyped=[]
for row in csv.DictReader(a.bom.open()):
 q=components[row['Designator']];assert q['manufacturer_part_number']==row['Manufacturer Part']
 product=json.loads((Path(__file__).parent/(row['LCSC Part #']+'-product.json')).read_text());assert product['sku']==row['LCSC Part #']and product['mpn']==row['Manufacturer Part']
 props={x['name']:x['value']for x in product.get('additionalProperty',[])}
 pair=next(((key,label)for key,label in [('resistance','Resistance'),('capacitance','Capacitance'),('inductance','Inductance')]if key in q),None)
 if pair:
  key,label=pair;actual=number(q[key]);selected=number(props[label])
  rows.append({'reference':q['name'],'field':key,'native':q[key],'catalogue':props[label],'match':math.isclose(actual,selected,rel_tol=1e-12,abs_tol=0)})
 elif any(key in props for key in ['Resistance','Capacitance','Inductance']):
  untyped.append({'reference':q['name'],'mpn':q['manufacturer_part_number'],'catalogueNominals':{key:props[key]for key in ['Resistance','Capacitance','Inductance']if key in props}})
assert len(rows)==233 and all(x['match']for x in rows)
assert {x['reference']for x in untyped}=={'C_CARRIER_HOLD','R_CARRIER_DUMP'}
print(json.dumps({'scope':'Typed nominal metadata consistency only; no hot/bias capacitance, current, thermal, tolerance or hardware qualification.','nativeSha256':hashlib.sha256(raw).hexdigest(),'bomSha256':hashlib.sha256(a.bom.read_bytes()).hexdigest(),'typedPassivesCompared':233,'allTypedNominalsMatch':True,'rows':rows,'customSourceRecordsWithoutTypedNominal':untyped,'physicalTested':False,'sourceChanged':False},indent=2))
