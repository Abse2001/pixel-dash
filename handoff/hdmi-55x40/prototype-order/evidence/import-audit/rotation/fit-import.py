#!/usr/bin/env python3
"""Read-only exact EasyEDA supplier library vs native numbered-pad orientation audit."""
import argparse,collections,csv,gzip,hashlib,json,math
from pathlib import Path
P=Path(__file__).resolve().parent;DEFAULT=Path('/workspace/hdmi-baseline/handoff/hdmi-55x40/prototype-order/single-board')
pa=argparse.ArgumentParser();pa.add_argument('--supplier',type=Path,default=Path('/workspace/hdmi-import-audit/supplier'));pa.add_argument('--native',type=Path,default=Path('/workspace/hdmi-ms-connector-paste-v1/candidate.circuit.json.gz'));pa.add_argument('--order',type=Path,default=DEFAULT);pa.add_argument('--output',type=Path,default=P);a=pa.parse_args();a.output.mkdir(exist_ok=True,parents=True)
H=lambda b:hashlib.sha256(b).hexdigest();raw=gzip.decompress(a.native.read_bytes());assert H(raw)=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6';r=json.loads(raw)
ss={x['source_component_id']:x for x in r if x['type']=='source_component'};pc={ss[x['source_component_id']]['name']:x for x in r if x['type']=='pcb_component'};sp={x['source_port_id']:x for x in r if x['type']=='source_port'};pp={x['pcb_port_id']:x for x in r if x['type']=='pcb_port'}
bom=list(csv.DictReader((a.order/'BOM.csv').open()));cpl=list(csv.DictReader((a.order/'CPL.csv').open()));ct={x['Designator']:x for x in cpl};parts={ref.strip():dict(x)for x in bom for ref in x['Designator'].split(',')};assert len(parts)==len(ct)==265 and set(parts)==set(ct)
def angle(x):return x%360
def signed(x):return(x+180)%360-180
def rot(p,d):
 t=math.radians(d);c,s=math.cos(t),math.sin(t);return(p[0]*c-p[1]*s,p[0]*s+p[1]*c)
def parse(code):
 f=a.supplier/'raw'/f'{code}.json'
 if not f.exists():return None,'missing cache'
 d=json.loads(f.read_bytes());result=d.get('result');detail=result.get('packageDetail')if isinstance(result,dict)else None
 if not detail:return None,'supplier response has no packageDetail'
 ds=detail['dataStr'];ds=json.loads(ds)if isinstance(ds,str)else ds;head=ds['head'];ox,oy=float(head['x']),float(head['y']);pads=collections.defaultdict(list)
 for s in ds['shape']:
  if not s.startswith('PAD~'):continue
  v=s.split('~');label=v[8].strip();x,y=(float(v[2])-ox)*.254,-(float(v[3])-oy)*.254
  pads[label].append({'x':x,'y':y,'width':float(v[4])*.254,'height':float(v[5])*.254,'padRotationRaw':float(v[11]or 0),'layerId':v[6]})
 return {'code':code,'uuid':detail['uuid'],'title':detail['title'],'headXYraw':[ox,oy],'head':head,'pads':dict(pads),'rawSha256':H(f.read_bytes())},None
def native(ref):
 c=pc[ref];ans={};errors=[]
 for pad in r:
  if pad['type']!='pcb_smtpad'or pad['pcb_component_id']!=c['pcb_component_id']:continue
  if not pad.get('pcb_port_id'):continue # mechanical lands are separately disclosed, not assigned invented electrical numbers
  port=pp[pad['pcb_port_id']];source=sp[port['source_port_id']];label=source['name']if ref in ['U1','U_DDR']else str(source['pin_number']);assert label not in ans
  ans[label]=(pad['x'],pad['y'])
 return ans
def fit(lib,targ,bottom=False,forced=None):
 labs=sorted(set(lib)&set(targ));ps=[(sum(p['x']for p in lib[l])/len(lib[l]),sum(p['y']for p in lib[l])/len(lib[l]))for l in labs];qs=[targ[l]for l in labs]
 if bottom:ps=[(-x,y)for x,y in ps]
 px,py=sum(x for x,y in ps)/len(ps),sum(y for x,y in ps)/len(ps);qx,qy=sum(x for x,y in qs)/len(qs),sum(y for x,y in qs)/len(qs)
 u=[(x-px,y-py)for x,y in ps];v=[(x-qx,y-qy)for x,y in qs]
 den=sum(x*x+y*y for x,y in u);assert den>0
 d=angle(math.degrees(math.atan2(sum(x*b-y*a for(x,y),(a,b)in zip(u,v)),sum(x*a+y*b for(x,y),(a,b)in zip(u,v)))))if forced is None else angle(forced)
 up=[rot(p,d)for p in u];err=[math.hypot(x-a,y-b)for(x,y),(a,b)in zip(up,v)]
 scale=sum(x*a+y*b for(x,y),(a,b)in zip(up,v))/den;serr=[math.hypot(scale*x-a,scale*y-b)for(x,y),(a,b)in zip(up,v)]
 rp=rot((px,py),d);t=(qx-rp[0],qy-rp[1]);area=max(abs(x*y2-y*x2)for x,y in u for x2,y2 in u)
 return {'angleDeg':d,'originTranslationWorldMm':t,'maxResidualMm':max(err),'rmsResidualMm':math.sqrt(sum(e*e for e in err)/len(err)),'diagnosticUniformScale':scale,'diagnosticScaledMaxResidualMm':max(serr),'numberedPins':len(labs),'noncollinear':area>1e-5,'matchedLabels':labs}
def topology(lib,targ,bottom,base):
 labs=sorted(set(lib)&set(targ));p=[(sum(v['x']for v in lib[k])/len(lib[k]),sum(v['y']for v in lib[k])/len(lib[k]))for k in labs];q=[targ[k]for k in labs]
 if bottom:p=[(-x,y)for x,y in p]
 pm=[sum(v[j]for v in p)/len(p)for j in [0,1]];qm=[sum(v[j]for v in q)/len(q)for j in [0,1]];u=[(x-pm[0],y-pm[1])for x,y in p];v=[(x-qm[0],y-qm[1])for x,y in q];candidates=[]
 for theta in [angle(base+k*90)for k in range(4)]:
  w=[rot(z,-theta)for z in v];sc=[]
  for j in [0,1]:
   den=sum(z[j]**2 for z in u);sc.append(sum(z[j]*t[j]for z,t in zip(u,w))/den if den>1e-12 else 1)
  err=max(math.hypot(sc[0]*x-a,sc[1]*y-b)for(x,y),(a,b)in zip(u,w))
  if all(.4<z<2.5 for z in sc):candidates.append({'angleDeg':theta,'axisScales':sc,'maxResidualMm':err})
 return min(candidates,key=lambda x:x['maxResidualMm'])if candidates else None
cache={};details=[];rows=[];header=[]
for ref,pr in parts.items():
 code=pr['LCSC Part #'];cache.setdefault(code,parse(code));lib,error=cache[code];c=pc[ref];q=native(ref);cr=ct[ref];assert abs(float(cr['Mid X'])-c['center']['x'])<1e-7 and abs(float(cr['Mid Y'])-c['center']['y'])<1e-7 and cr['Layer'].lower()==c['layer']
 row={'ref':ref,'selected_mpn':pr['Comment'],'supplier_code':code,'side':c['layer'],'current_mid_x_mm':float(cr['Mid X']),'current_mid_y_mm':float(cr['Mid Y']),'raw_native_cpl_deg':float(cr['Rotation']),'supplier_package_uuid':'','supplier_package_title':'','native_numbered_pad_count':len(q),'supplier_label_count':0,'matched_pin_count':0,'numbered_label_coverage':'','fitted_library_angle_ccw_deg':'','labelled_reference_angle_delta_deg':'','nonpolar_180_equivalent':ref.startswith(('R_','C_','L_','FB_'))and len(q)==2,'nearest_nonpolar_equivalent_delta_deg':'','supplier_origin_fit_x_mm':'','supplier_origin_fit_y_mm':'','origin_fit_minus_current_center_x_mm':'','origin_fit_minus_current_center_y_mm':'','max_rigid_center_residual_mm':'','scaled_shape_residual_mm':'','status':'','machine_library_zero_proven':False,'safe_to_apply_as_JLC_CPL':False}
 if error:row['status']='UNRESOLVED: '+error;rows.append(row);continue
 labels=set(lib['pads']);overlap=labels&set(q);row.update(supplier_package_uuid=lib['uuid'],supplier_package_title=lib['title'],supplier_label_count=len(labels),matched_pin_count=len(overlap),numbered_label_coverage='complete'if set(q)<=labels else'missing native labels: '+','.join(sorted(set(q)-labels)))
 if len(overlap)<2:row['status']='UNRESOLVED: fewer than2 common labelled pads';rows.append(row);continue
 f=fit(lib['pads'],q,c['layer']=='bottom');delta=signed(f['angleDeg']-float(cr['Rotation']));dx,dy=f['originTranslationWorldMm'][0]-c['center']['x'],f['originTranslationWorldMm'][1]-c['center']['y'];near=signed(delta)
 if row['nonpolar_180_equivalent']:near=min([signed(delta),signed(delta+180)],key=abs)
 top=topology(lib['pads'],q,c['layer']=='bottom',float(cr['Rotation']))
 if top and top['maxResidualMm']<.001 and len(q)>2:
  f['axisTopologyFit']=top;f['angleDeg']=top['angleDeg'];delta=signed(top['angleDeg']-float(cr['Rotation']));near=delta
 complete=set(q)<=labels;status='exact numbered center fit'if complete and f['maxResidualMm']<.001 else'numbered orientation with geometry variant'if complete and f['diagnosticScaledMaxResidualMm']<.12 else'UNRESOLVED geometry/labels; no import correction inferred'
 if top and top['maxResidualMm']<.001 and complete:status='numbered orientation with axis-scaled geometry variant'if f['maxResidualMm']>=.001 else'exact numbered center fit'
 if ref in ['J1','J2']:
  remap={str(n):lib['pads'][str(101-(n+1)//2 if n%2 else n//2)]for n in range(1,101)};hf=fit(remap,q,True,forced=0);assert hf['maxResidualMm']<.001
  badparity=fit(remap,q,False);header.append({'omitMirrorRemappedMaxResidualMm':badparity['maxResidualMm'],'ref':ref,'rawSequentialLabelsDoNotMatch':True,'rawRigidMaxResidualMm':f['maxResidualMm'],'diagnosticOnlyRemap':'nativeodd(2k-1) -> supplier101-k; nativeeven2k -> supplierk','remappedFit':hf,'physicalHiroseIndexStillUnverified':True,'cplChangeAuthorized':False})
  status='CUSTOM HEADER REFERENCE REQUIRED: supplier perimeter labels differ from native CM4 interleaved numbers'
 row.update(fitted_library_angle_ccw_deg=round(f['angleDeg'],8),labelled_reference_angle_delta_deg=round(delta,8),nearest_nonpolar_equivalent_delta_deg=round(near,8),supplier_origin_fit_x_mm=round(f['originTranslationWorldMm'][0],8),supplier_origin_fit_y_mm=round(f['originTranslationWorldMm'][1],8),origin_fit_minus_current_center_x_mm=round(dx,8),origin_fit_minus_current_center_y_mm=round(dy,8),max_rigid_center_residual_mm=round(f['maxResidualMm'],8),scaled_shape_residual_mm=round(f['diagnosticScaledMaxResidualMm'],8),status=status)
 details.append({'ref':ref,'supplierCode':code,'supplierRawSha256':lib['rawSha256'],'packageUuid':lib['uuid'],'rawCurrentCpl':cr,'supplierToNativeModel':'q=R(theta)*Mx*p+t'if c['layer']=='bottom'else'q=R(theta)*p+t','supplierToCartesian':'p=((x-headX)*.254,-(y-headY)*.254)','fit':f,'nativeLabelsNotInSupplier':sorted(set(q)-labels),'supplierLabelsNotInNativeElectricalPads':sorted(labels-set(q)),'physicalManufacturerMarkOrMachineZeroNotInferred':True})
 rows.append(row)
with(a.output/'all265-library-reference-fit.csv').open('w',newline='')as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
(a.output/'numbered-fit-details.json').write_text(json.dumps(details,indent=2)+'\n')
# Actual asymmetric multi-pin controls: opposite orientation, omit required bottom mirror and wrong pin numbering.
controls=[]
for ref in ['U_HDMI','U_LS','U_CARRIER_LEVEL','U1','U_DDR']:
 pr=parts[ref];lib,error=cache[pr['LCSC Part #']]
 if error:continue
 q=native(ref);good=fit(lib['pads'],q,pc[ref]['layer']=='bottom');wrong=fit(lib['pads'],q,pc[ref]['layer']=='bottom',forced=good['angleDeg']+180)
 controls.append({'ref':ref,'control':'force opposite labelled orientation','goodMaxResidualMm':good['maxResidualMm'],'badMaxResidualMm':wrong['maxResidualMm'],'rejected':wrong['maxResidualMm']>good['maxResidualMm']+.3})
 if pc[ref]['layer']=='bottom':
  bad=fit(lib['pads'],q,False);controls.append({'ref':ref,'control':'omit bottom component mirror','badMaxResidualMm':bad['maxResidualMm'],'goodMaxResidualMm':good['maxResidualMm'],'rejected':bad['maxResidualMm']>good['maxResidualMm']+.3})
 if ref=='U_LS'and '1'in q and'2'in q:
  bq=dict(q);bq['1'],bq['2']=bq['2'],bq['1'];bad=fit(lib['pads'],bq,False);controls.append({'ref':ref,'control':'swap pin1/pin2 target binding','badMaxResidualMm':bad['maxResidualMm'],'goodMaxResidualMm':good['maxResidualMm'],'rejected':bad['maxResidualMm']>good['maxResidualMm']+.3})
for h in header:controls.append({'ref':h['ref'],'control':'reject supplier perimeter numbering as a rigid placement correction','rawResidualMm':h['rawRigidMaxResidualMm'],'remappedResidualMm':h['remappedFit']['maxResidualMm'],'rejected':h['rawRigidMaxResidualMm']>1 and h['remappedFit']['maxResidualMm']<.001})
for h in header:controls.append({'ref':h['ref'],'control':'omit bottom mirror in independently explicit custom interleaved header reference','goodResidualMm':h['remappedFit']['maxResidualMm'],'badResidualMm':h['omitMirrorRemappedMaxResidualMm'],'rejected':h['omitMirrorRemappedMaxResidualMm']>1})
lib,error=cache[parts['U1']['LCSC Part #']];wrongY={k:[dict(z,y=-z['y'])for z in vs]for k,vs in lib['pads'].items()};bad=fit(wrongY,native('U1'),False);controls.append({'ref':'U1','control':'misread EasyEDA Ydown as Yup','badResidualMm':bad['maxResidualMm'],'rejected':bad['maxResidualMm']>1})
assert all(q['rejected']for q in controls),controls
(a.output/'header-numbering-diagnostic.json').write_text(json.dumps(header,indent=2)+'\n')
proposal=[];changes=[]
for cr in cpl:
 row=next(x for x in rows if x['ref']==cr['Designator']);out=dict(cr)
 if row['status'].startswith(('exact numbered','numbered orientation'))and isinstance(row['fitted_library_angle_ccw_deg'],float):
  theta=row['fitted_library_angle_ccw_deg'];d=signed(theta-float(cr['Rotation']))
  if row['nonpolar_180_equivalent']:
   theta=min([theta,angle(theta+180)],key=lambda z:abs(signed(z-float(cr['Rotation']))));d=signed(theta-float(cr['Rotation']))
  if abs(d)>.1:
   out['Rotation']=str(round(theta,8));changes.append({'ref':cr['Designator'],'beforeDeg':float(cr['Rotation']),'candidateEasyEDAReferenceDeg':theta,'deltaDeg':d,'status':row['status'],'originChanged':False,'factoryMachineZeroProven':False})
 proposal.append(out)
with(a.output/'supplier-reference-CPL.csv').open('w',newline='')as f:
 w=csv.DictWriter(f,fieldnames=list(cpl[0]));w.writeheader();w.writerows(proposal)
(a.output/'candidate-reference-changes.json').write_text(json.dumps(changes,indent=2)+'\n')
(a.output/'negative-controls.json').write_text(json.dumps(controls,indent=2)+'\n')
assert len(proposal)==265
for old,new in zip(cpl,proposal):
 assert all(old[k]==new[k]for k in ['Designator','Mid X','Mid Y','Layer'])
assert len(changes)==7 and set(x['ref']for x in changes)=={'Q_CARRIER_DISCHARGE','U_CARRIER_LEVEL','U_CARRIER_I2C','U_CM4_PG1','U_GPIO_1V8','U_CPU_WARM','U_CARRIER_DISCHARGE'}
for change in changes:
 detail=next(x for x in details if x['ref']==change['ref']);change.update(supplierCode=detail['supplierCode'],supplierRawSha256=detail['supplierRawSha256'],packageUuid=detail['packageUuid'],allNumberedPinsCompared=detail['fit']['numberedPins'],axisTopologyFit=detail['fit'].get('axisTopologyFit'))
(a.output/'candidate-reference-changes.json').write_text(json.dumps(changes,indent=2)+'\n')
summary={'candidateCplSha256':H((a.output/'supplier-reference-CPL.csv').read_bytes()),'changedTopReferences':len(changes),'all265CentersAndSidesRetainedExactly':True,'bottomAnglesChanged':False,'negativeControlsRejected':len(controls),'nativeSha256':H(raw),'bomSha256':H((a.order/'BOM.csv').read_bytes()),'cplSha256':H((a.order/'CPL.csv').read_bytes()),'rows':len(rows),'supplierCodes':len(cache),'cachedFootprints':sum(v[0]is not None for v in cache.values()),'statusCounts':dict(collections.Counter(x['status']for x in rows)),'nonpolar180EquivalentRefs':sum(x['nonpolar_180_equivalent']for x in rows),'labelledAngleDeltaOver0_1degRefs':[x['ref']for x in rows if isinstance(x['labelled_reference_angle_delta_deg'],float)and abs(x['labelled_reference_angle_delta_deg'])>.1],'remainingCriticalManufacturerMarkGaps':['J1/J2 actual plug index and machine library zero','Y_OSC0 distinct lid pin1 mark not specified'],'originFitIsNotMidpointCorrection':True,'machineLibraryZeroProven':False,'canonicalCplModified':False}
(a.output/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
