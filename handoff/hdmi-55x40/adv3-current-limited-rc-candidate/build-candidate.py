#!/usr/bin/env python3
"""Isolated source/footprint proposal; no native board, global copper or adoption."""
import argparse
import hashlib
import json
import math
from pathlib import Path

p=argparse.ArgumentParser();p.add_argument('out',type=Path);a=p.parse_args()
a.out.mkdir(parents=True,exist_ok=False)
rows=[];nets={};locations={}
sub='subcircuit_source_group_1';group='pcb_group_0'
def net(name):
    if name not in nets:
        nets[name]='source_net_adv3rc_'+name
        rows.append(dict(type='source_net',source_net_id=nets[name],name=name,
                         member_source_group_ids=['source_group_0'],subcircuit_id=sub,
                         subcircuit_connectivity_map_key='adv3rc_'+name))
    return nets[name]
def rounded_square(x,y):
    points=[]
    for cx,cy,start in [(x+.055,y+.055,0),(x-.055,y+.055,90),
                        (x-.055,y-.055,180),(x+.055,y-.055,270)]:
        for i in range(17):
            theta=math.radians(start+i*90/16)
            points.append(dict(x=cx+.05*math.cos(theta),y=cy+.05*math.sin(theta)))
    return points
def component(ref,mpn,kind,value,center,body,pads,paste=False):
    sid='source_component_adv3rc_'+ref;cid='pcb_component_adv3rc_'+ref
    source=dict(type='source_component',source_component_id=sid,name=ref,
                source_group_id='source_group_0',ftype=kind,manufacturer_part_number=mpn)
    if kind=='simple_resistor':source['resistance']=value
    if kind=='simple_capacitor':source['capacitance']=value
    rows.extend([source,dict(type='pcb_component',pcb_component_id=cid,
                            source_component_id=sid,center=dict(x=center[0],y=center[1]),
                            footprint_origin=dict(x=center[0],y=center[1]),width=body[0],height=body[1],
                            layer='top',rotation=0,subcircuit_id=sub,pcb_group_id=group,do_not_place=False)])
    locations[ref]=dict(mpn=mpn,localCenterMm=center,bodyMaxMm=body)
    for index,(name,func,x,y,w,h,signal) in enumerate(pads,1):
        x+=center[0];y+=center[1]
        sp='source_port_adv3rc_'+ref+'_'+name;pp='pcb_port_adv3rc_'+ref+'_'+name
        padid='pcb_smtpad_adv3rc_'+ref+'_'+name
        port=dict(type='source_port',source_port_id=sp,source_component_id=sid,
                  pin_number=index,name=name,port_hints=[name,func,'pin'+name],subcircuit_id=sub)
        if signal is not None:port['subcircuit_connectivity_map_key']='adv3rc_'+signal
        rows.extend([port,dict(type='pcb_port',pcb_port_id=pp,source_port_id=sp,
                               pcb_component_id=cid,x=x,y=y,layers=['top'],subcircuit_id=sub,pcb_group_id=group)])
        if signal is not None:
            rows.append(dict(type='source_trace',source_trace_id='source_trace_adv3rc_'+ref+'_'+name,
                             connected_source_port_ids=[sp],connected_source_net_ids=[net(signal)],
                             subcircuit_id=sub,subcircuit_connectivity_map_key='adv3rc_'+signal))
        pad=dict(type='pcb_smtpad',pcb_smtpad_id=padid,pcb_port_id=pp,pcb_component_id=cid,
                 x=x,y=y,shape='circle' if paste else 'rect',layer='top',
                 port_hints=[name],is_covered_with_solder_mask=False,subcircuit_id=sub,pcb_group_id=group)
        if paste:pad['radius']=.1;pad['soldermask_margin']=.05
        else:pad['width']=w;pad['height']=h
        rows.append(pad)
        if paste:
            rows.append(dict(type='pcb_solder_paste',pcb_solder_paste_id='paste_'+padid,
                             pcb_component_id=cid,pcb_smtpad_id=padid,layer='top',shape='polygon',
                             points=rounded_square(x,y),subcircuit_id=sub))

# Primary p4 TOP view, YBH0006-C02 p21/22/23,4226594/A03/2021.
# A1 atupperleft. No extra EP. The low-current part is NOT the C/L variant.
pins=[('A1','ON',-.2,.4,'CARRIER_LDO_3V3'),('A2','FLT',.2,.4,None),
      ('B1','VIN',-.2,0,'CARRIER_LDO_3V3'),('B2','VOUT',.2,0,'ADV3_SWITCHED'),
      ('C1','GND',-.2,-.4,'GND'),('C2','ILIM',.2,-.4,'ADV3_ILIM')]
component('U_ADV3_LIMIT','TPS22950YBHR','simple_chip',None,[0,0],[.726,1.126],
          [(n,f,x,y,.2,.2,s)for n,f,x,y,s in pins],True)
def passive(ref,mpn,kind,value,center,body,pitch,w,h,n1,n2):
    component(ref,mpn,kind,value,center,body,
              [('1','1',-pitch,0,w,h,n1),('2','2',pitch,0,w,h,n2)])
passive('R_ADV3_DAMP','TNPW080510R0BEED','simple_resistor',10,[2.3,0],[2.1,1.4],
        .95,.9,1.45,'ADV3_SWITCHED','ADV_3V3')
passive('C_ADV3_LIMIT_IN','CL10B105KA8NNNC','simple_capacitor',1e-6,[-2.2,0],[1.7,.9],
        .7,.8,.9,'CARRIER_LDO_3V3','GND')
passive('R_ADV3_ILIM_A','TNPW040219K1BEED','simple_resistor',19100,[0,-1.5],[1.05,.55],
        .475,.55,.6,'ADV3_ILIM','ADV3_ILIM_MID')
passive('R_ADV3_ILIM_B','TNPW0402100RBEED','simple_resistor',100,[1.5,-1.5],[1.05,.55],
        .475,.55,.6,'ADV3_ILIM_MID','GND')
# The PG resistor is a separate explicit source-only operation, preserving its
# actual native/95-fragment footprint,ports and position when later integrated.
pg=dict(type='source_component',source_component_id='source_component_pgapp_R_VIDEO_SENSE_ADV3_UP',
        name='R_VIDEO_SENSE_ADV3_UP',source_group_id='source_group_0',ftype='simple_resistor',
        manufacturer_part_number='TNPU0603 40K2 0.02% T-50 ET1 e3',resistance=40200)
raw=json.dumps(rows,separators=(',',':')).encode()
(a.out/'rc.fragment.json').write_bytes(raw)
(a.out/'pg-source.proposed.json').write_text(json.dumps(pg,indent=2)+'\n')
# Independent isolated IC coupon, exact same records as producer, not an
# alternate fake package. Both orientations are generated for export checks.
owned=[q for q in rows if q.get('pcb_component_id')=='pcb_component_adv3rc_U_ADV3_LIMIT'
       or q.get('source_component_id')=='source_component_adv3rc_U_ADV3_LIMIT']
assert len(owned)==26
(a.out/'top.coupon.json').write_text(json.dumps(owned,indent=2)+'\n')
bottom=json.loads(json.dumps(owned))
for q in bottom:
    if q['type']=='pcb_component':q['layer']='bottom'
    if 'x' in q:q['x']=-q['x']
    if 'layer' in q:q['layer']='bottom'
    if 'layers' in q:q['layers']=['bottom']
    if 'points' in q:
        for pt in q['points']:pt['x']=-pt['x']
(a.out/'bottom.coupon.json').write_text(json.dumps(bottom,indent=2)+'\n')
contract=dict(kind='UNADOPTED_CURRENT_LIMITED_ADV3_RC_SOURCE_AND_FOOTPRINT',
              producerSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              fragmentSha256=hashlib.sha256(raw).hexdigest(),parts=locations,
              retiresExistingL_ADV_3=True,retireOldOwnedSourceAndAttachedCopperExplicitly=True,
              replacesPgUpResistor={'ref':pg['name'],'oldOhm':40700,'newOhm':40200,
                                  'oldTcrPpmPerK':5,'newTcrPpmPerK':5,
                                  'noGeometryOrPortChangePermitted':True},
              sourceInput='CARRIER_LDO_3V3_PRE_LIMITER',enableTiedToOwnVin=True,
              nominalIlimSeriesOhm=[19100,100],allGlobalNetsNeedCanonicalRebinding=True,
              outputCapacitorRetained='C_ADV_3 existing10uF + endpoint100nF; Ceff≥0.5uF requirement',
              onlyIcPasteProvided=True,passivePasteRequiresExistingManufacturerOverlay=True,
              requiresIndependentPrimaryPeerAndCam=True,fullBoardCamPassed=False,
              nativeAdopted=False,manufacturingHold=True)
(a.out/'fragment-contract.json').write_text(json.dumps(contract,indent=2)+'\n')
print(contract['fragmentSha256'])
