#!/usr/bin/env python3
"""Separate internal-only RAW source proposal. No board copper or adoption."""
import pathlib,json,hashlib,argparse
root=pathlib.Path(__file__).parent
ap=argparse.ArgumentParser();ap.add_argument('--placements',type=pathlib.Path);ap.add_argument('--prefix',default='internal-raw');options=ap.parse_args()
source=(root.parent/'carrier-ldo-closeout-candidate/build-fragment.py').read_text().split('# Existingaux')[0].replace('auxlt3041_','internalraw_')
exec(compile(source,'component-primitives','exec'))
f={1:('EN','GPIO_IO'),2:('PG',None),3:('FB','RAW_INTERNAL_FB'),4:('GND','GND'),5:('SW','RAW_INTERNAL_SW'),6:('VIN','VIN_5V')}
pads=[]
for pin,x,y,w in [(1,-.65,.5,.6),(2,-.65,0,.6),(3,-.65,-.5,.6),(4,.45,-.5,1),(5,.45,0,1),(6,.45,.5,1)]:
 name,n=f[pin];pads.append((pin,name,x,y,w,.25 if pin<4 else .2,n))
comp('U_RAW_INTERNAL','TPS62824ADMQR',-19.0,15.8,'top',[1.55,1.55],pads)
comp('L_RAW_INTERNAL','TFM201610ALM-R47MTAA',-14.5,16.2,'top',[2.2,1.8],[(1,'SW',-.9,0,.6,1.6,'RAW_INTERNAL_SW'),(2,'OUT',.9,0,.6,1.6,'CM4_3V3')],'simple_inductor',.47e-6)
passive2('C_RAW_INTERNAL_IN','CL31B226KPHNNNE',-16.8,17.6,'top','VIN_5V','GND',22e-6,'1206',True,True)
# CIN pin1 faces VIN downwards; rotate both actual lands and primary reference.
for q in records:
 if q['type']=='pcb_smtpad' and q['pcb_component_id'].endswith('C_RAW_INTERNAL_IN'):q['y']=35.2-q['y']
 if q['type']=='pcb_port' and q['pcb_component_id'].endswith('C_RAW_INTERNAL_IN'):q['y']=35.2-q['y']
passive2('C_RAW_INTERNAL_OUT','CL31B226KPHNNNE',-12.3,18.25,'top','CM4_3V3','GND',22e-6,'1206',True)
passive2('R_RAW_INTERNAL_UP','TNPW040254K2BEED',-20.4,15.6,'top','CM4_3V3','RAW_INTERNAL_FB',54200,vertical=True)
passive2('R_RAW_INTERNAL_DN','TNPW040212K0BEED',-20.4,14.2,'top','RAW_INTERNAL_FB','GND',12000,vertical=True)
passive2('C_RAW_INTERNAL_FF','CL05C102JB5NNNC',-21.7,15.6,'top','CM4_3V3','RAW_INTERNAL_FB',1e-9,cap=True,vertical=True)
for q in records:
 if q['type']=='pcb_component':
  name=next(z['name'] for z in records if z['type']=='source_component' and z['source_component_id']==q['source_component_id'])
  if name=='C_RAW_INTERNAL_IN':q['rotation']=90
  elif name in ['R_RAW_INTERNAL_UP','R_RAW_INTERNAL_DN','C_RAW_INTERNAL_FF']:q['rotation']=270
if options.placements:
 changes=json.loads(options.placements.read_text())
 for name,xy in changes.items():
  pc=next(q for q in records if q['type']=='pcb_component' and next(s['name'] for s in records if s['type']=='source_component' and s['source_component_id']==q['source_component_id'])==name)
  dx,dy=xy[0]-pc['center']['x'],xy[1]-pc['center']['y'];pc['center']={'x':xy[0],'y':xy[1]};pc['footprint_origin']=pc['center'].copy();locations[name]['centerMm']=xy
  for q in records:
   if q.get('pcb_component_id')==pc['pcb_component_id'] and 'x'in q:q['x']+=dx;q['y']+=dy
raw=json.dumps(records,separators=(',',':')).encode();(root/(options.prefix+'.fragment.json')).write_bytes(raw)
retire=json.loads((root.parent/'raw-buck-x7r22-candidate/retire-names.json').read_text())
(root/'retire-names.json').write_text(json.dumps(retire,indent=2)+'\n')
c=dict(name='INTERNAL_RAW_TPS62824A_3V310',fragmentSha256=hashlib.sha256(raw).hexdigest(),parts=locations,retireByNameBeforeInstall=retire,globalNetBindingRequired=True,globalCopperCopied=False,allPasteOmitted=True,geometryIsPlacementProposalOnly=True,outputIsInternalCm4_3v3NotCarrierOutput=True,carrierRequiresSeparateLt3041AndLimiter=True,pin2PgDeliberatelyFloating=True,enableBoundToGpioSupplyNotSoftwareGpio=True,manufacturingApproval=False,physicalPass=False)
(root/('fragment-contract.json' if options.prefix=='internal-raw' else options.prefix+'.contract.json')).write_text(json.dumps(c,indent=2)+'\n');print(c['fragmentSha256'])
