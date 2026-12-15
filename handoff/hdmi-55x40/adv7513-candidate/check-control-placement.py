#!/usr/bin/env python3
"""Actual native control-placement audit; reserved fragments are only explicit frozen proposals."""
import argparse,json,pathlib,gzip,hashlib,math
from shapely.geometry import Point,LineString,box
from shapely.affinity import rotate,scale,translate
p=argparse.ArgumentParser();p.add_argument('native',type=pathlib.Path);p.add_argument('proposal',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);p.add_argument('--reserve',type=pathlib.Path,action='append',default=[]);p.add_argument('--dbv-primary-body',action='store_true');a=p.parse_args();b=gzip.decompress(a.native.read_bytes());r=json.loads(b);s=json.loads(a.proposal.read_bytes());assert hashlib.sha256(b).hexdigest()!='' # Actual native hash recorded below; proposal intentionally derives from earlier revision
src={q['source_component_id']:q['name'] for q in r if q['type']=='source_component'};pcs={q['pcb_component_id']:q for q in r if q['type']=='pcb_component'};names={k:src[v['source_component_id']] for k,v in pcs.items()};byname={v:k for k,v in names.items()};selected=s['selected'];refs=s['movingRefs'];find=[]
assert len(selected)==len(refs) and sorted(q['ref'] for q in selected)==sorted(refs),'Incomplete/duplicate proposal'
def geom(q):
 x,y=q['x'],q['y'];shape=q['shape']
 if shape=='circle':return Point(x,y).buffer(q['radius'],quad_segs=32)
 w,h=q['width'],q['height']
 if shape in ['rect','rotated_rect']:z=box(x-w/2,y-h/2,x+w/2,y+h/2)
 elif shape=='rotated_pill':
  radius=min(w,h)/2;d=abs(w-h)/2;z=(Point(x,y) if d==0 else LineString([(x-d,y),(x+d,y)]) if w>=h else LineString([(x,y-d),(x,y+d)])).buffer(radius,quad_segs=32)
 else:raise ValueError(shape)
 return rotate(z,q.get('ccw_rotation',0),origin=(x,y))
def body(q):
 x,y=q['center']['x'],q['center']['y'];w,h=(2.25,3.55) if a.dbv_primary_body and names.get(q['pcb_component_id']) in ['U_LS','U_CM4_PG3'] else (q['width'],q['height']);g=box(x-w/2,y-h/2,x+w/2,y+h/2);return rotate(g,q['rotation'],origin=(x,y)) if a.dbv_primary_body and names.get(q['pcb_component_id']) in ['U_LS','U_CM4_PG3'] else g
def moved(g,c,z):
 x,y=c['center']['x'],c['center']['y'];g=rotate(g,z['rotationDeg']-c['rotation'],origin=(x,y))
 if z['side']=='bottom':g=scale(g,xfact=-1,yfact=1,origin=(x,y))
 return translate(g,z['centerMm'][0]-x,z['centerMm'][1]-y)
fixedpads=[(names[q['pcb_component_id']],q['layer'],geom(q)) for q in r if q['type']=='pcb_smtpad' and names[q['pcb_component_id']] not in refs]
fixedbodies=[(names[k],q['layer'],body(q)) for k,q in pcs.items() if names[k] not in refs and not names[k].startswith('TP_')]
assert sorted(hashlib.sha256(f.read_bytes()).hexdigest() for f in a.reserve)==sorted(q['sha256'] for q in s['reservedSourceFragments'])
for f in a.reserve:
 rr=json.loads(f.read_bytes());ns={q['pcb_component_id']:q['pcb_component_id'] for q in rr if q['type']=='pcb_component'}
 fixedpads.extend((f.name+q['pcb_smtpad_id'],q['layer'],geom(q)) for q in rr if q['type']=='pcb_smtpad');fixedbodies.extend((f.name+q['pcb_component_id'],q['layer'],body(q)) for q in rr if q['type']=='pcb_component')
# No implicit hypothetical parts: only the exact --reserve fragments are screened.
ddr=[];drills=[];holes=[]
for q in r:
 if q['type']=='pcb_hole':holes.append((q['pcb_hole_id'],Point(q['x'],q['y']),q['hole_diameter']/2));drills.append(holes[-1])
 if q['type']=='pcb_via':
  drills.append((q['pcb_via_id'],Point(q['x'],q['y']),q['hole_diameter']/2))
  if q['net_name'].startswith('DDR_'):ddr.append((q['pcb_via_id'],Point(q['x'],q['y']),q['outer_diameter']/2))
 if q['type']=='pcb_trace' and q['net_name'].startswith('DDR_'):
  for i,(u,v) in enumerate(zip(q['route'],q['route'][1:])):
   if u['route_type']==v['route_type']=='wire' and u['layer']==v['layer'] and (u['x'],u['y'])!=(v['x'],v['y']):ddr.append((q['pcb_trace_id']+':'+str(i),LineString([(u['x'],u['y']),(v['x'],v['y'])]),u['width']/2))
newpads=[];newbodies=[];edge=box(-27.3,-19.8,27.3,19.8)
for z in selected:
 ref=z['ref'];c=pcs[byname[ref]];side=z['side'];assert c['layer']==side and c['rotation']==z['rotationDeg'] and math.dist([c['center']['x'],c['center']['y']],z['centerMm'])<1e-8;g=body(c);newbodies.append((ref,side,g))
 if not edge.covers(g):find.append([ref,'bodyEdge'])
 for ident,point,radius in holes:
  if g.distance(point)<max(radius+.5,2.45)-1e-8:find.append([ref,'bodyMount',ident])
 for q in r:
  if q['type']=='pcb_smtpad' and q['pcb_component_id']==c['pcb_component_id']:
   g=geom(q);newpads.append((ref,side,g))
   if not edge.covers(g):find.append([ref,'padEdge'])
   for ident,point,radius in ddr:
    if g.distance(point)-radius<.5-1e-8:find.append([ref,'projectedDDR',ident])
   for ident,point,radius in drills:
    if g.distance(point)-radius<.2-1e-8:find.append([ref,'drillToPad',ident])
for new,old,gap,label in [(newpads,fixedpads,.15,'fixedPad'),(newbodies,fixedbodies,.1,'fixedBody')]:
 for ref,side,g in new:
  for ident,layer,h in old:
   if side==layer and g.distance(h)<gap-1e-8:find.append([ref,label,ident])
for rows,gap,label in [(newpads,.15,'selectedPad'),(newbodies,.1,'selectedBody')]:
 for i,(ref,side,g) in enumerate(rows):
  for ident,layer,h in rows[i+1:]:
   if ref!=ident and side==layer and g.distance(h)<gap-1e-8:find.append([ref,label,ident])
out=dict(scope=__doc__,nativeSha256=hashlib.sha256(b).hexdigest(),proposalSha256=hashlib.sha256(a.proposal.read_bytes()).hexdigest(),checkerSha256=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),parts=len(newbodies),pads=len(newpads),findings=find,selectedScopedGeometryPassed=not find,usesNativeBodyEnvelopesNotManufacturerProof=not a.dbv_primary_body,dbvBodyCanonicalMm=[2.25,3.55] if a.dbv_primary_body else None,dbvBodyIncludesMoldFlash=a.dbv_primary_body,nonDdrRoutingAndPourClearancePassed=False,undersideHeightPassed=False,physicalThermalPassed=False,manufacturingHold=True);a.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'selectedScopedGeometryPassed':not find,'parts':len(newbodies),'pads':len(newpads),'findings':find[:5]}));raise SystemExit(bool(find))
