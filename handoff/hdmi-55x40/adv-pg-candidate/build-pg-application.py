#!/usr/bin/env python3
"""Initial PG source/placement trial, distinct from immutable reference coupon."""
import pathlib,json,hashlib,math,argparse
root=pathlib.Path(__file__).parent
ap=argparse.ArgumentParser();ap.add_argument('--source-contract',type=pathlib.Path);ap.add_argument('--ldo-fragment',type=pathlib.Path);ap.add_argument('--placements',type=pathlib.Path);ap.add_argument('--output-prefix',default='pg-application');task_options=ap.parse_args()
s=(root.parent/'carrier-ldo-closeout-candidate/build-fragment.py').read_text().split('# Existingaux')[0]
s=s.replace('auxlt3041_','pgapp_');exec(compile(s,'reviewed-component-primitives','exec'))
contract=json.loads((task_options.source_contract or root/'source-netlist-contract.json').read_text());parts=contract['parts']
ref=json.loads((root/'reference-coupon.fragment.json').read_text());refsc={q['source_component_id']:q for q in ref if q['type']=='source_component'};refsp={q['source_port_id']:q for q in ref if q['type']=='source_port'};refpp={q['pcb_port_id']:q for q in ref if q['type']=='pcb_port'}
layout={
 'U_VIDEO_PG_A':('REF_LTC2962',19.2,10,'bottom',0,[3.1,3.1],.8),
 'U_VIDEO_PG_B':('REF_LTC2962',23,11,'bottom',0,[3.1,3.1],.8),
 'U_VIDEO_PG_SWITCH':('REF_TMUX1511',26,13.2,'bottom',0,[1.9,2.7],.55),
 'U_VIDEO_SW':('REF_LVC1G07',13.5,16,'top',90,[1.9,2.65],1.1),
}
host_path=root/'pg-host-placement.json'
host_selected=json.loads(host_path.read_text()) if host_path.exists() else {}
if host_selected:
 assert set(host_selected)=={'U_VIDEO_SW','C_VIDEO_SW'}
 h=host_selected['U_VIDEO_SW'];old=layout['U_VIDEO_SW'];layout['U_VIDEO_SW']=(old[0],h['x'],h['y'],h['side'],h['rotation'],old[5],old[6])
for name,(rname,x,y,side,angle,body,height) in layout.items():
 rc=next(q for q in ref if q['type']=='pcb_component' and refsc[q['source_component_id']]['name']==rname)
 pads=[];c,sn=math.cos(math.radians(angle)),math.sin(math.radians(angle))
 for q in ref:
  if q['type']!='pcb_smtpad' or q['pcb_component_id']!=rc['pcb_component_id']:continue
  rp=refsp[refpp[q['pcb_port_id']]['source_port_id']];pin=rp['pin_number'];dx,dy=q['x']-rc['center']['x'],q['y']-rc['center']['y'];w,h=q['width'],q['height']
  xx,yy=c*dx-sn*dy,sn*dx+c*dy
  if angle%180==90:w,h=h,w
  pads.append((pin,rp['name'],xx,yy,w,h,parts[name]['pins'][str(pin)]))
 bx,by=body if angle%180==0 else body[::-1]
 comp(name,parts[name]['mpn'],x,y,side,[bx,by],pads)
 for q in records:
  if q['type']=='pcb_component' and q['source_component_id']=='source_component_pgapp_'+name:q['rotation']=angle
# Fixed decouplers are a first physical proposal; none is silently moved/adopted.
fixed={'C_VIDEO_PG_A':(22,8.7,'bottom',180),'C_VIDEO_PG_B':(25.25,10.1,'bottom',180),
 'C_VIDEO_PG_SWITCH':(26.15,15.15,'bottom',0),'C_VIDEO_SW':(11.5,17.1,'top',180)}
if host_selected:
 h=host_selected['C_VIDEO_SW'];fixed['C_VIDEO_SW']=(h['x'],h['y'],h['side'],h['rotation'])
# Remaining resistor grid is an intentionally unqualified initial packing.
remaining=[n for n in parts if n not in layout and n not in fixed]
grid=[(x,y,'bottom',0) for y in [3.0,4.5,6.0,9.0,10.5,12.0,13.5] for x in [19.5,22.0,24.0,26.0]]
placement_path=task_options.placements or root/'pg-passive-placement.json'
if placement_path.exists():
 selected=json.loads(placement_path.read_text());assert set(selected)==set(remaining)
else:selected={n:dict(zip(['x','y','side','rotation'],grid[i])) for i,n in enumerate(remaining)}
for name in remaining+list(fixed):
 part=parts[name];pos=selected.get(name)
 if pos:x,y,side,rotation=pos['x'],pos['y'],pos['side'],pos['rotation']
 else:x,y,side,rotation=fixed[name]
 value=part.get('ohm',part.get('capacitanceFarad'));cap='capacitanceFarad' in part
 mpn=part.get('mpn',part.get('manufacturerOrderDescription'))
 size='0603' if ('0603' in mpn or 'TNPU0603' in mpn) else '0402'
 part_nets=[part['pins']['1'],part['pins']['2']]
 passive2(name,mpn,x,y,side,*part_nets,value,size,cap)
 if rotation:
  # RotatecanonicalTOPthenBOTTOMmirror: M*R(theta)=R(-theta)*M.
  phi=math.radians(-rotation if side=='bottom' else rotation)
  cc,ss=math.cos(phi),math.sin(phi)
  pcid='pcb_component_pgapp_'+name
  for q in records:
   if q.get('pcb_component_id')==pcid and q['type'] in ['pcb_smtpad','pcb_port']:
    dx,dy=q['x']-x,q['y']-y;q['x']=x+cc*dx-ss*dy;q['y']=y+ss*dx+cc*dy
    if q['type']=='pcb_smtpad' and rotation%180==90:q['width'],q['height']=q['height'],q['width']
   if q.get('pcb_component_id')==pcid and q['type']=='pcb_component':
    q['rotation']=rotation
    if rotation%180==90:q['width'],q['height']=q['height'],q['width']
  if rotation%180==90:locations[name]['bodyMaxMm']=locations[name]['bodyMaxMm'][::-1]
# PrimaryVishay28779p8: TNPU0603maximumlength1.70mm, notTNPW0603's1.60.
source_by_id={q['source_component_id']:q for q in records if q['type']=='source_component'}
for q in records:
 if q['type']=='pcb_component' and source_by_id[q['source_component_id']].get('manufacturer_part_number','').startswith('TNPU0603'):
  q['width'],q['height']=((.95,1.70) if q.get('rotation',0)%180==90 else (1.70,.95))
# SourcecontractnetidentityisnormalizedacrossnewPGandnewLDOcohorts.
ldo=json.loads((task_options.ldo_fragment or root/'adv-ldo.fragment.json').read_text());records.extend(ldo)
names={q['subcircuit_connectivity_map_key']:q['name'] for q in records if q['type']=='source_net'}
for q in records:
 k=q.get('subcircuit_connectivity_map_key')
 if k in names:q['subcircuit_connectivity_map_key']='pgapp_'+names[k]
b=json.dumps(records,separators=(',',':')).encode();(root/(task_options.output_prefix+'.fragment.json')).write_bytes(b)
out=dict(sourceNetlistContractSha256=hashlib.sha256((task_options.source_contract or root/'source-netlist-contract.json').read_bytes()).hexdigest(),kind='INITIAL_PG_APPLICATION_PACKING_NOT_NATIVE_ADOPTED',sha256=hashlib.sha256(b).hexdigest(),
 icLayout={n:{'center':[v[1],v[2]],'side':v[3],'rotation':v[4],'canonicalBodyIncludingFlash':v[5],'heightMaxMm':v[6]} for n,v in layout.items()},
 fixedDecouplers=fixed,resistorPlacement=selected,includesAdvLdoFragmentSha256=hashlib.sha256((task_options.ldo_fragment or root/'adv-ldo.fragment.json').read_bytes()).hexdigest(),
 sourcePortEcoMandatory=True,unrouted=True,noPaste=True,physicalPass=False,manufacturingReady=False)
(root/(task_options.output_prefix+'.contract.json')).write_text(json.dumps(out,indent=2)+'\n');print(out['sha256'])
