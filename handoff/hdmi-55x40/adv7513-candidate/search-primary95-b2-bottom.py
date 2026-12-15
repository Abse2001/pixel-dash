#!/usr/bin/env python3
import gzip,json,math,sys
from pathlib import Path
from shapely import STRtree
from shapely.geometry import box
from shapely.affinity import rotate,translate
from shapely.ops import unary_union
from via_diagnostic_geometry import SHA,model,record_hash
raw=gzip.decompress(Path('/workspace/hdmi-adv-primary95-west-caps-v64/native-floorplan.circuit.json.gz').read_bytes());assert SHA(raw)=='61ea7c922e7d1cb92f56d2c6a536148831eb727d8f38c93db135dcbd63c5099d';r=json.loads(raw);sc={q['source_component_id']:q for q in r if q['type']=='source_component'};c=next(q for q in r if q['type']=='pcb_component'and sc[q['source_component_id']]['name']=='C_ADV_STAR_B2');cid=c['pcb_component_id'];ids={q['pcb_smtpad_id']for q in r if q['type']=='pcb_smtpad'and q['pcb_component_id']==cid};obs,holes=model(r);moving=[o for o in obs if o['id']in ids];assert len(moving)==2;fixed=[o for o in obs if o['layer']=='bottom'and o['id']not in ids];tree=STRtree([o['geometry']for o in fixed]);ht=STRtree([h['center'].buffer(h['radius'])for h in holes]);ddr=unary_union([o['geometry']for o in obs if o['kind']!='pour'and(o['net'].startswith(('DDR_','VREF'))or o['net']=='VDDS_DDR')]);catpath=Path('/workspace/hdmi-carrier-ldo/handoff/hdmi-55x40/primary-power-source-contract/catalogue-r4.json');cb=catpath.read_bytes();assert SHA(cb)=='c90f7895888733e97e076aa9c98cfbc228e3d8abea55cf9cbb354b810fe46640';cat=json.loads(cb);bodies=[];unknown=[]
for q in r:
 if q['type']!='pcb_component'or q['layer']!='bottom'or q['pcb_component_id']==cid:continue
 s=sc[q['source_component_id']];entry=cat['byMpn'].get(s.get('manufacturer_part_number'));binding=cat['byBaselineSource'].get(s['source_component_id'])
 if entry is None and binding and binding['sourceComponentSha256']==record_hash(s):entry=binding
 if entry is None:unknown.append(s['name']);continue
 x,y=q['center']['x'],q['center']['y'];w,h=entry['bodyMaxMm'];bodies.append((s['name'],rotate(box(x-w/2,y-h/2,x+w/2,y+h/2),q.get('rotation',0),origin=(x,y))))
bt=STRtree([g for _,g in bodies]);hits=[];rejections={};old=(c['center']['x'],c['center']['y']);count=0
for ix in range(69):
 for iy in range(33):
  x,y=round(-21.6+ix*.1,4),round(-14.9+iy*.1,4)
  for angle in [0,90,180,270]:
   count+=1;body=rotate(box(x-.9,y-.5,x+.9,y+.5),angle,origin=(x,y));reason=None
   if any(body.distance(bodies[int(j)][1])<.1-1e-8 for j in bt.query(body.buffer(.101))):reason='known-body'
   projected=[]
   if reason is None:
    for p in moving:
     g=translate(rotate(p['core'],angle,origin=old),xoff=x-old[0],yoff=y-old[1]);projected.append((p,g))
     if g.distance(ddr)<.5-1e-8:reason='DDR';break
     if g.distance(box(-27.5,-20,27.5,20).boundary)<.2-1e-8:reason='edge';break
     if any(g.distance(holes[int(j)]['center'])-holes[int(j)]['radius']<.2-1e-8 for j in ht.query(g.buffer(.3))):reason='bore';break
     for j in tree.query(g.buffer(.3)):
      o=fixed[int(j)]
      if o['net']==p['net']:continue
      gap=g.distance(o['core'])-o['radius'];required=.15 if o['kind']=='pad'else .1
      if gap<required-1e-8:reason='Cu';break
     if reason:break
   if reason:rejections[reason]=rejections.get(reason,0)+1
   else:hits.append(dict(centerMm=[x,y],rotation=angle,distanceFromOriginal62Mm=math.dist((x,y),(-19.2,-12.6)),knownBodyClear=True,padCuBoreDdrEdgeClear=True))
hits.sort(key=lambda q:(q['distanceFromOriginal62Mm'],q['rotation']));report=dict(nativeSha256=SHA(raw),producerSha256=SHA(Path(__file__).read_bytes()),catalogueSha256=SHA(cb),tested=count,rejections=rejections,scopedClearCount=len(hits),best=hits[:30],unknownBottomBodyReferences=unknown,unknownBodiesNotQualified=True,noNativeEdits=True);Path('/workspace/hdmi-primary95-b2-bottom-search.json').write_text(json.dumps(report,indent=2)+'\n');print(count,'poses clear',len(hits),json.dumps(hits[:5]))
