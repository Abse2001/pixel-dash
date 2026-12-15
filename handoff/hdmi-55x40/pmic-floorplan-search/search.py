#!/usr/bin/env python3
"""Read-only rigid PMIC cohort placement opportunities on pinned incomplete ADV v11.
Analytic core/radius distances; no routing, geometry edits, source adoption or release.
"""
import argparse,pathlib,json,gzip,hashlib,math,collections
from shapely.geometry import Point,LineString,box
from shapely.affinity import rotate,translate,scale
from shapely.strtree import STRtree
p=argparse.ArgumentParser();p.add_argument('native',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args();raw=gzip.decompress(a.native.read_bytes());sha=hashlib.sha256(raw).hexdigest();assert sha=='8e7deae0f92fe9152d22b1a14088e6738e155ceba486d223dd8f4ff8834b87d3';c=json.loads(raw);src={q['source_component_id']:q['name'] for q in c if q['type']=='source_component'};pcs={q['pcb_component_id']:q for q in c if q['type']=='pcb_component'};names={k:src[q['source_component_id']] for k,q in pcs.items()};members={k for k,n in names.items() if n=='U_PMIC' or n.startswith(('C_PMIC_','L_PMIC'))};assert len(members)==21;pmic=next(q for k,q in pcs.items() if names[k]=='U_PMIC');pivot=(pmic['center']['x'],pmic['center']['y']);moving=[];fixed={};bodies={};bodymeta={};movingbody=[];holes=[q for q in c if q['type']=='pcb_hole'];ddr=[]
def shape(q):
 x,y=q['x'],q['y'];t=q['shape']
 if t=='circle':return Point(x,y),q['radius']
 if t in ['rect','rotated_rect']:return rotate(box(x-q['width']/2,y-q['height']/2,x+q['width']/2,y+q['height']/2),q.get('ccw_rotation',0),origin=(x,y)),0
 if t=='rotated_pill':
  r=min(q['width'],q['height'])/2;d=abs(q['width']-q['height'])/2;g=Point(x,y) if d==0 else LineString([(x-d,y),(x+d,y)]) if q['width']>=q['height'] else LineString([(x,y-d),(x,y+d)]);return rotate(g,q.get('ccw_rotation',0),origin=(x,y)),r
 raise ValueError(t)
def physical(g,r):return g.buffer(r,quad_segs=32) if r else g
for q in c:
 if q['type']=='pcb_smtpad':
  core,r=shape(q);ref=names[q['pcb_component_id']];ly=q['layer']
  if ref=='C_BULK_CORE1':ly='bottom'  # Sideflip plus180deg keeps global padXY and pin-net mapping.
  row=dict(core=core,r=r,ref=ref,id=q['pcb_smtpad_id'],layer=ly)
  if q['pcb_component_id'] in members:moving.append(row)
  elif not row['ref'].startswith('TP_'):fixed.setdefault(row['layer'],[]).append(row)
 if q['type']=='pcb_trace' and q['net_name'].startswith('DDR_'):
  for i,(s,t) in enumerate(zip(q['route'],q['route'][1:])):
   if s['route_type']==t['route_type']=='wire' and s['layer']==t['layer'] and (s['x'],s['y'])!=(t['x'],t['y']):ddr.append(dict(core=LineString([(s['x'],s['y']),(t['x'],t['y'])]),r=s['width']/2,ref=q['net_name'],id=q['pcb_trace_id']+':'+str(i),layer=s['layer']))
 if q['type']=='pcb_via' and q['net_name'].startswith('DDR_'):ddr.append(dict(core=Point(q['x'],q['y']),r=q['outer_diameter']/2,ref=q['net_name'],id=q['pcb_via_id'],layer='all'))
for cid,q in pcs.items():
 if names[cid].startswith('TP_'):continue
 x,y=q['center']['x'],q['center']['y'];ly='bottom' if names[cid]=='C_BULK_CORE1' else q['layer'];g=box(x-q['width']/2,y-q['height']/2,x+q['width']/2,y+q['height']/2)
 if cid in members:movingbody.append((names[cid],q['layer'],g))
 else:bodies.setdefault(ly,[]).append(g);bodymeta.setdefault(ly,[]).append(names[cid])
assert all(q['layer']==ly for ly,rows in fixed.items() for q in rows),'Layer/index mismatch'
ftrees={ly:STRtree([physical(q['core'],q['r']) for q in rows]) for ly,rows in fixed.items()};btrees={ly:STRtree(gs) for ly,gs in bodies.items()};dtree=STRtree([physical(q['core'],q['r']) for q in ddr]);maxr=max(q['r'] for rows in fixed.values() for q in rows);dmax=max(q['r'] for q in ddr)
def move(g,deg,dx,dy):return translate(rotate(g,deg,origin=pivot),dx,dy)
rows=[];grid_count=0
for deg in [0,180]:
 for xi in range(-20,3,2):
  for yi in range(55,96,2):
   dx,dy=xi/10,yi/10;grid_count+=1;hard=[];pads=[];body=[]
   for q in moving:
    core=move(q['core'],deg,dx,dy);r=q['r'];ly=q['layer'];g=physical(core,r)
    # Broad phase has extra conservative radius collar. Acceptance uses cores.
    for i in ftrees[ly].query(core.buffer(r+maxr+.151,quad_segs=16)):
     other=fixed[ly][i];distance=core.distance(other['core'])-r-other['r']
     if distance<.15-1e-9:pads.append(dict(moving=q['ref'],fixed=other['ref'],movingPad=q['id'],fixedPad=other['id'],layer=ly,distanceMm=distance))
    for h in holes:
     distance=core.distance(Point(h['x'],h['y']))-r-h['hole_diameter']/2
     if distance<.2-1e-9:hard.append(dict(kind='npth',ref=q['ref'],object=q['id'],hole=h['pcb_hole_id'],distanceMm=distance))
    if not box(-27.3+r,-19.8+r,27.3-r,19.8-r).covers(core):hard.append(dict(kind='edge',ref=q['ref'],object=q['id']))
    for i in dtree.query(core.buffer(r+dmax+.501,quad_segs=16)):
     other=ddr[i];distance=core.distance(other['core'])-r-other['r']
     if distance<.5-1e-9:hard.append(dict(kind='projectedDdrGuard',ref=q['ref'],object=q['id'],ddr=other['id'],net=other['ref'],distanceMm=distance))
   for ref,ly,g0 in movingbody:
    g=move(g0,deg,dx,dy)
    for i in btrees[ly].query(g.buffer(.101)):
     distance=g.distance(bodies[ly][i])
     if distance<.1-1e-9:body.append(dict(moving=ref,fixed=bodymeta[ly][i],layer=ly,distanceMm=distance))
    for h in holes:
     distance=g.distance(Point(h['x'],h['y']))-h['hole_diameter']/2
     if distance<.5-1e-9:hard.append(dict(kind='bodyMountKeepout',ref=ref,hole=h['pcb_hole_id'],distanceMm=distance))
   locked={'U1','U_DDR','J1','J2','U_HDMI_ADV','U_VIDEO_ISO','C_BULK_CORE1','C_BULK_CORE2','C_OSC0_IN','C_OSC0_OUT','X1'}
   hard.extend(dict(kind='retainedProtectedPadOrBody',ref=q['moving'],fixed=q['fixed'],layer=q['layer'],distanceMm=q['distanceMm']) for q in pads+body if q['fixed'] in locked)
   fixedrefs=sorted({q['fixed'] for q in pads+body});rows.append(dict(rotationDeg=deg,translationMm=[dx,dy],newPmicCenterMm=[pivot[0]+dx,pivot[1]+dy],hardFindingCount=len(hard),movingHardRefs=sorted({q['ref'] for q in hard}),extraFixedRelocationRefs=fixedrefs,padFindingCount=len(pads),conservativeBodyFindingCount=len(body),hardFindings=hard,padFindings=pads,bodyFindings=body))
rows.sort(key=lambda q:(q['hardFindingCount'],len(q['extraFixedRelocationRefs']),q['padFindingCount']+q['conservativeBodyFindingCount'],q['rotationDeg'],q['translationMm']));best=rows[:12];r=dict(nativeSha256=sha,scriptSha256=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),scope=__doc__,cohortMembers=sorted(names[k] for k in members),cohortParts=len(members),cohortPads=len(moving),fixedPadCount=sum(map(len,fixed.values())),ddrPrimitives=len(ddr),gridCentersChecked=grid_count,projectedAdditionalMove={'ref':'C_BULK_CORE1','fromLayer':'top','toLayer':'bottom','centerMm':[16.2,9.5],'relativeRotationDeg':180,'globalPadXyUnchanged':True,'implementedInNative':False},fixedHardRefs=['U1','U_DDR','J1','J2','U_HDMI_ADV','U_VIDEO_ISO','C_BULK_CORE1','C_BULK_CORE2','C_OSC0_IN','C_OSC0_OUT','X1'],gridSpec={'rotationDeg':[0,180],'dxMm':[-2,.2,.2],'dyMm':[5.5,9.5,.2]},zeroHardCandidates=sum(q['hardFindingCount']==0 for q in rows),zeroPadAndBodyCandidates=sum(q['hardFindingCount']==0 and not q['extraFixedRelocationRefs'] for q in rows),bestCandidates=best,manufacturingApproval=False,geometryChanged=False,limitations=['ProjectedC_BULK_CORE1 sideflip must also be checked against its own fixed neighbors; this script only screens moving PMIC against it','Other nets existing traces/pours/vias are not fixed placement obstacles: they require separately checked rerouting','Native body rectangles are conservative envelopes, not new manufacturer body dimensions','0.5mm all-layer DDR signal guard does not validate its power/return planes or altered PMIC supply behavior','No thermal/loop/EMI/DC/CAM or component lifetime approval']);a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k not in ['bestCandidates','limitations','cohortMembers']},indent=2));print(json.dumps([{k:v for k,v in q.items() if k not in ['hardFindings','padFindings','bodyFindings']} for q in best[:3]],indent=2))
