"""Supplier numbered land-pattern comparison, not automatic footprint replacement.
Read-only inputs; arbitrary residual/dimension differences are observations.
"""
from pathlib import Path
import argparse,json,gzip,hashlib,re,math,collections
import numpy as np
p=argparse.ArgumentParser();p.add_argument('--supplier',type=Path,required=True);p.add_argument('--bom',type=Path,required=True);p.add_argument('--native',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();H=lambda b:hashlib.sha256(b).hexdigest();b=a.native.read_bytes();b=gzip.decompress(b)if b[:2]==b'\x1f\x8b'else b;assert H(b)=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6';native=json.loads(b)
import csv
bom=list(csv.DictReader(a.bom.open()));refcode={ref:r['LCSC Part #']for r in bom for ref in r['Designator'].split(',')};refmpn={ref:r['Comment']for r in bom for ref in r['Designator'].split(',')}
components={r['source_component_id']:r for r in native if r['type']=='source_component'};ports={r['source_port_id']:r for r in native if r['type']=='source_port'};pcbports={r['pcb_port_id']:r for r in native if r['type']=='pcb_port'};pcs={r['source_component_id']:r for r in native if r['type']=='pcb_component'};nativepads=collections.defaultdict(list)
def pin(r,ref):
 name=r.get('name','');return name if ref in ['U1','U_DDR'] and re.fullmatch('[A-Z]+[0-9]+',name)else str(r.get('pin_number',name.removeprefix('pin')))
for r in native:
 if r['type']!='pcb_smtpad' or r.get('pcb_port_id')not in pcbports:continue
 s=ports[pcbports[r['pcb_port_id']]['source_port_id']];ref=components[s['source_component_id']]['name'];w=r.get('width',2*r.get('radius',0));h=r.get('height',2*r.get('radius',0));nativepads[ref].append(dict(pin=pin(s,ref),x=r['x'],y=r['y'],w=w,h=h,shape=r['shape'],padId=r['pcb_smtpad_id'],sourcePortId=s['source_port_id']))
def findpkg(v):
 if isinstance(v,dict):
  if 'dataStr'in v and 'title'in v:return v
  for q in v.values():
   z=findpkg(q)
   if z:return z
 return None
def parse(path):
 raw=path.read_bytes();v=json.loads(raw);pkg=v.get('result',{}).get('packageDetail') or findpkg(v)
 if pkg is None:raise ValueError('No packageDetail dataStr found')
 d=pkg['dataStr'];d=json.loads(d)if isinstance(d,str)else d;ox=float(d['head']['x']);oy=float(d['head']['y']);ps=[]
 for s in d['shape']:
  if not s.startswith('PAD~'):continue
  f=s.split('~');rot=float(f[11] or 0);w=float(f[4])*.254;h=float(f[5])*.254
  if rot%180==90:w,h=h,w
  ps.append(dict(pin=str(f[8]),x=(float(f[2])-ox)*.254,y=-(float(f[3])-oy)*.254,w=w,h=h,shape=f[1],rotation=rot,rawFields=f))
 assert ps;return {'file':str(path),'sha256':H(raw),'title':pkg['title'],'pads':ps}
sup={};errors=[]
for path in a.supplier.rglob('*.json'):
 m=re.search(r'C\d+',path.name)
 if not m or path.name.endswith('-receipt.json'):continue
 try:q=parse(path)
 except Exception as e:errors.append({'file':str(path),'reason':str(e)});continue
 if m[0]in sup and sup[m[0]]['sha256']!=q['sha256']:errors.append({'file':str(path),'reason':'duplicateSKU payloads; first package retained'});continue
 sup[m[0]]=q
rows=[]
for ref,code in refcode.items():
 row={'ref':ref,'sku':code,'mpn':refmpn[ref]};rows.append(row)
 if code not in sup:row['status']='supplier_package_unavailable';continue
 q=sup[code];row['supplierFileSha256']=q['sha256'];row['supplierTitle']=q['title'];npads=nativepads[ref];spads=q['pads'];row['supplierMechanicalPadsSeparatelyReviewed']=[]
 if ref in ['J1','J2']:
  row['supplierMechanicalPadsSeparatelyReviewed']=[v for v in spads if v['pin'] in ['101','102','103','104']];spads=[v for v in spads if v['pin'] not in ['101','102','103','104']]
 ns=collections.Counter(v['pin']for v in npads);ss=collections.Counter(v['pin']for v in spads);row['nativePadCount']=sum(ns.values());row['supplierPadCount']=sum(ss.values());row['nativeOnlyPins']=list((ns-ss).elements());row['supplierOnlyPins']=list((ss-ns).elements())
 if ref in ['U1','U_DDR'] and not all(re.fullmatch('[A-Z]+[0-9]+',v['pin'])for v in spads):row['status']='BGA_numeric_supplier_requires_primary_ball_index_map';continue
 if ns!=ss or any(c!=1 for c in ns.values()):row['status']='numbered_pad_inventory_difference_manual_review';continue
 ordered=sorted(ns);n={v['pin']:v for v in npads};s={v['pin']:v for v in spads};X=np.array([[s[k]['x'],s[k]['y']]for k in ordered]);Y=np.array([[n[k]['x'],n[k]['y']]for k in ordered]);xc=X.mean(0);yc=Y.mean(0);mirror=np.diag([-1.,1.])if pcs[components[next(k for k,v in components.items()if v['name']==ref)]['source_component_id']]['layer']=='bottom'else np.eye(2)
 u,sv,vt=np.linalg.svd((X-xc).T@(Y-yc));R=u@vt;sideDet=-1 if np.linalg.det(mirror)<0 else 1
 if np.linalg.det(R)*sideDet<0:u[:,-1]*=-1;R=u@vt
 fitted=(X-xc)@R+yc;diff=np.linalg.norm(fitted-Y,axis=1);theta=math.degrees(math.atan2(R[0,1],R[0,0]));per=[]
 for i,k in enumerate(ordered):
  sd=np.abs(R).T@np.array([s[k]['w'],s[k]['h']]);per.append({'pin':k,'centerResidualMm':float(diff[i]),'nativeDimensionsMm':[n[k]['w'],n[k]['h']],'supplierDimensionsAfterRigidTransformMm':sd.tolist(),'dimensionDeltaMm':[float(n[k]['w']-sd[0]),float(n[k]['h']-sd[1])],'nativeShape':n[k]['shape'],'supplierShape':s[k]['shape']})
 row.update(status='matched_numbers_geometric_observations_not_defect_verdict',rigidDeterminant=float(np.linalg.det(R)),rotationFromSupplierDeg=theta,rigidMatrix=R.tolist(),supplierCentroidMm=xc.tolist(),nativeCentroidMm=yc.tolist(),maxCenterResidualMm=float(max(diff)),rmsCenterResidualMm=float(np.sqrt(np.mean(diff**2))),pinObservations=per)
out={'nativeSha256':H(b),'refsRequested':len(rows),'mpnSkuPairs':len(set(zip(refmpn.values(),refcode.values()))),'supplierSkusParsed':len(sup),'supplierErrors':errors,'scope':'Numberedpad inventories and side-constrained rigid geometry only. SupplierCAD is not manufacturer dimensional authority; differences need primary/registered-land review. No automaticECO.','rows':rows};a.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'refs':len(rows),'supplierSkusParsed':len(sup),'statusCounts':dict(collections.Counter(r['status']for r in rows))}))
