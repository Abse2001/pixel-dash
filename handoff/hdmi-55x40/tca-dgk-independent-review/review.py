#!/usr/bin/env python3
"""Independent primary DGK pin/land + old source identity audit; extract actual placed coupon."""
import pathlib,json,gzip,hashlib,argparse,copy
p=argparse.ArgumentParser();p.add_argument('native',type=pathlib.Path);p.add_argument('baseline',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True)
raw=gzip.decompress(a.native.read_bytes());oldraw=gzip.decompress(a.baseline.read_bytes());assert hashlib.sha256(raw).hexdigest()=='af69660668ab29c606663e2b066518b88aa431822fc5386820a5816ea79c0efe';assert hashlib.sha256(oldraw).hexdigest()=='8e7deae0f92fe9152d22b1a14088e6738e155ceba486d223dd8f4ff8834b87d3';r=json.loads(raw);old=json.loads(oldraw)
# PrimarySCPS242D pinfunctions p4; TOPlandp26mirrorXforBOTTOM.
coords={1:(2.2,.975),2:(2.2,.325),3:(2.2,-.325),4:(2.2,-.975),5:(-2.2,-.975),6:(-2.2,-.325),7:(-2.2,.325),8:(-2.2,.975)}
functions={1:'VCCA',2:'SCLA',3:'SDAA',4:'GND',5:'EN',6:'SDAB',7:'SCLB',8:'VCCB'}
nets={1:'GPIO_IO',2:'SCL0',3:'SDA0',4:'GND',5:'RUN_PG',6:'SDA0_OUT',7:'SCL0_OUT',8:'CARRIER_3V3_LIMITED'}
def audit(rows):
 errors=[];checks=0
 def ck(ok,msg):
  nonlocal checks
  checks+=1
  if not ok:errors.append(msg)
 src=next(q for q in rows if q['type']=='source_component' and q['name']=='U_CARRIER_I2C');sid=src['source_component_id'];pc=next(q for q in rows if q['type']=='pcb_component' and q['source_component_id']==sid);cid=pc['pcb_component_id'];osp={q['source_port_id']:q for q in old if q['type']=='source_port' and q['source_component_id']==sid};sp={q['source_port_id']:q for q in rows if q['type']=='source_port' and q['source_component_id']==sid};pp={q['pcb_port_id']:q for q in rows if q['type']=='pcb_port'};labels={q.get('subcircuit_connectivity_map_key'):q['name'] for q in rows if q['type']=='source_net'}
 ck(src['manufacturer_part_number']=='TCA9517DGKR' and not src.get('supplier_part_numbers'),'exact new package and retired supplier code');o=next(q for q in old if q['type']=='source_component' and q['name']=='U_CARRIER_I2C');ck(o['manufacturer_part_number']=='TCA9517DR','old exact package');ck({k:v for k,v in src.items() if k not in ['manufacturer_part_number','supplier_part_numbers']}=={k:v for k,v in o.items() if k not in ['manufacturer_part_number','supplier_part_numbers']},'only reviewed component source fields changed');ck(sp==osp and len(sp)==8,'all eight source port identities/full rows unchanged');ck(pc['center']=={'x':19,'y':-16.5} and pc['layer']=='bottom' and pc['rotation']==0,'explicit actual candidate pose')
 pads=[q for q in rows if q['type']=='pcb_smtpad' and q['pcb_component_id']==cid];ck(len(pads)==8,'eight lands');pins=[];witness=[]
 for q in pads:
  po=pp[q['pcb_port_id']];s=sp[po['source_port_id']];pin=s['pin_number'];pins.append(pin);ck(pin in coords,'valid physical pin')
  if pin not in coords:continue
  dx,dy=coords[pin];x,y=19+dx,-16.5+dy
  ck(max(abs(q['x']-x),abs(q['y']-y))<1e-8,'pin'+str(pin)+' primary bottom position');ck(q['shape']=='rect' and q['width']==1.4 and q['height']==.45 and q['layer']=='bottom','pin'+str(pin)+' rectangular land envelope');ck(q['soldermask_margin']==.025,'pin'+str(pin)+' explicit nominal mask');ck(po['pcb_component_id']==cid and po['x']==q['x'] and po['y']==q['y'] and po['layers']==['bottom'],'pin'+str(pin)+' PCB port binding/registration');ck(labels[s['subcircuit_connectivity_map_key']]==nets[pin],'pin'+str(pin)+' function-to-source net');ps=[z for z in rows if z['type']=='pcb_solder_paste' and z.get('pcb_smtpad_id')==q['pcb_smtpad_id']];ck(len(ps)==1 and all(ps[0].get(k)==q.get(k) for k in ['x','y','width','height','shape','layer','pcb_component_id']),'pin'+str(pin)+' explicit nominal paste');witness.append(dict(pin=pin,function=functions[pin],net=nets[pin],sourcePort=s['source_port_id']))
 ck(sorted(pins)==list(range(1,9)),'unique complete physical pin mapping');return errors,checks,witness,sid,cid
errors,checks,witness,sid,cid=audit(r);assert not errors,errors
negative=[]
for case in ['wrong-bottom-mirror','source-port-swapped','wrong-package']:
 t=copy.deepcopy(r)
 if case=='wrong-bottom-mirror':
  for q in t:
   if q['type']=='pcb_smtpad' and q['pcb_component_id']==cid:q['x']=38-q['x']
 elif case=='source-port-swapped':
  pps=[q for q in t if q['type']=='pcb_port' and q['pcb_component_id']==cid];pps[0]['source_port_id'],pps[1]['source_port_id']=pps[1]['source_port_id'],pps[0]['source_port_id']
 else:next(q for q in t if q['type']=='source_component' and q['source_component_id']==sid)['manufacturer_part_number']='TCA9517ADGKR'
 ee,_,_,_,_=audit(t);assert ee;negative.append(dict(case=case,rejected=True,examples=ee[:3]))
coupon=[q for q in r if q.get('source_component_id')==sid or q.get('pcb_component_id')==cid];data=json.dumps(coupon,separators=(',',':')).encode();(a.output/'actual-placed-coupon.circuit.json').write_bytes(data)
out=dict(scope=__doc__,nativeSha256=hashlib.sha256(raw).hexdigest(),baselineSha256=hashlib.sha256(oldraw).hexdigest(),checkerSha256=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),couponSha256=hashlib.sha256(data).hexdigest(),checks=checks,passed=True,errors=errors,pinFunctions=witness,negativeControls=negative,
 primary=dict(url='https://www.ti.com/lit/ds/symlink/tca9517.pdf',sha256='3affd28ba6c0ba3abf3bc58481efcd6518738b2d3d3547e1267508747b1681cd',revision='SCPS242D',functionPdfPage=4,orderTablePdfPage=18,drawing='DGK0008A4214862/A04/2023',outlinePdfPage=25,landPdfPage=26,packagePagesRenderedAndVisuallyInspected=True),
 package=dict(bareBodyXYMaxMm=[3.1,3.1],moldFlashYEachSideMaxMm=.15,interleadFlashXEachSideMaxMm=.25,conservativeBodyXYMaxMm=[3.6,3.4],heightMaxMm=1.1,canonicalFrame='Xacross leadrows/Yalongpins atrotation0'),
 rawVccaSourceEcoAdopted=False,rectangularCuDoesNotImplementPrimaryR05Corners=True,rectangularPasteNominalOnly=True,maskPasteStencilAndSolderQualified=False,fullNativeAndPhysicalMatingFitPassed=False,manufacturingHold=True);(a.output/'review.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'passed':True,'checks':checks,'negativeControls':len(negative),'couponSha256':out['couponSha256']}))
