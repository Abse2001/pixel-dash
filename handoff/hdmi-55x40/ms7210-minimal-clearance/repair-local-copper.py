"""Guarded minimal original-MS passive ECO: local ties, one reroute, bounded pour clearance cuts.

Produces a HELD candidate for complete connectivity/DRC/export/CAM gates.
No via, hole, chip, connector, DDR signal or HDMI differential trace is edited.
"""
import argparse,json,gzip,copy,hashlib,importlib.util,math
from pathlib import Path
from shapely.geometry import Point,LineString,Polygon,box
from shapely.ops import nearest_points,unary_union
from shapely.affinity import translate
H=lambda b:hashlib.sha256(b).hexdigest();C=lambda q:json.dumps(q,sort_keys=True,separators=(',',':')).encode()
s=importlib.util.spec_from_file_location('geo',Path(__file__).with_name('local-copper-geometry.py'));geo=importlib.util.module_from_spec(s);s.loader.exec_module(geo)
p=argparse.ArgumentParser();p.add_argument('native',type=Path);p.add_argument('routeProposal',type=Path);p.add_argument('output',type=Path);p.add_argument('--verify-existing',action='store_true');a=p.parse_args();raw=a.native.read_bytes();assert H(raw)=='dc8594a478bf2b09ad74ce9a255cbf1d716475cb56a81498977520e004c83a2e';rows=json.loads(raw);original=copy.deepcopy(rows);cu,holes,padnet=geo.context(rows);rmap={q.get(q['type']+'_id'):q for q in rows};byid={q['id']:q for q in cu};rp=json.loads(a.routeProposal.read_bytes());assert rp['nativeSha256']==H(raw)and rp['found']
assert rp['removedTraceIds']==['source_net_57_'+str(i)for i in range(17,22)]
new=[];ties=[]
def wire(ident,net,layer,path,width,source=None):
 assert len(path)>=2 and min(math.dist(u,v)for u,v in zip(path,path[1:]))>1e-9
 q=dict(type='pcb_trace',pcb_trace_id=ident,net_name=net,route=[dict(route_type='wire',x=float(x),y=float(y),width=width,layer=layer)for x,y in path],subcircuit_id='subcircuit_source_group_1',connectsTo=[])
 if source:q.update(source_trace_id=source['source_trace_id'],connection_name=source['connection_name'])
 new.append(q);return q
wire('ms_release_runpg_cm4_3v3_local','CM4_3V3','top',rp['path'],.1,rmap['source_net_57_17'])
specs=[('pcb_smtpad_1210','source_net_0_59',.15),('pcb_smtpad_1211','source_net_74_4',.15),('pcb_smtpad_1281','m_via_940',.15),('pcb_smtpad_1282','source_net_0_74',.15),('pcb_smtpad_1280','m_via_938',.15),('pcb_smtpad_1242','source_net_80_3',.1),('pcb_smtpad_779','m_via_439',.15)]
for padid,targetid,width in specs:
 pad=rmap[padid];net=padnet(pad);options=[q for q in cu if q['id']==targetid and q['layer']==pad['layer']];assert options and all(q['net']==net for q in options)
 center=Point(pad['x'],pad['y']);target=min(options,key=lambda q:center.distance(q['core']));end=nearest_points(center,target['core'])[1]
 path=[(center.x,center.y),(end.x,end.y)];wire('ms_release_tie_'+padid,net,pad['layer'],path,width)
 ties.append(dict(padId=padid,targetId=targetid,net=net,layer=pad['layer'],widthMm=width,path=path))
rows=[q for q in rows if q.get('pcb_trace_id')not in rp['removedTraceIds']]+new
cu2,_,_=geo.context(rows);padids={c['id']for c in cu2 if c['kind']=='pad'and c['row']['pcb_component_id']in {'pcb_component_'+str(i)for i in [16,26,37,44,45,46,48,199,213,229,245,246]}}
tools=[q for q in cu2 if q['id']in padids or q['row']in new];cutters={};hard=[]
for q in tools:
 for fixed in cu2:
  if q is fixed or q['layer']!=fixed['layer']or q['net']==fixed['net']or fixed['id']in padids or fixed['row']in new:continue
  gap=q['core'].distance(fixed['core'])-q['radius']-fixed['radius'];limit=.15 if q['kind']==fixed['kind']=='pad'else .1
  if gap<limit-1e-9:
   if fixed['kind']=='pour':cutters.setdefault(fixed['id'],[]).append(q['core'].buffer(q['radius']+limit+.00001,quad_segs=64))
   else:hard.append(dict(editedId=q['id'],editedNet=q['net'],fixedId=fixed['id'],fixedNet=fixed['net'],gapMm=gap,requiredMm=limit))
assert not hard,json.dumps(hard)
# Actual DDR+.5 and all436secondary windows are hard exclusions on ALLlayers.
# Pour cuts also exclude the legacy broad box; foreign passive ties inside
# that box are recorded individually for independent ECO review.
module=geo.MODULE;f=(module/'ddr/frozen-layout.json').read_bytes();sec=(module/'frozen-inputs/protected-secondary.json').read_bytes()
assert H(f)=='4e6483b82ac82cc4fe8e79bbf7c23d141e0e8b2be22051818dc8ae8d647a531a' and H(sec)=='c163bd03549d01f3cade256ff759aabb896a4378f2be4d9bf9aee64dd9a50ced'
historicalBox=translate(box(*json.loads(f)['protectedBoxMm']),50.2,-17)
protected=unary_union([translate(Polygon([(v['x'],v['y'])for v in w['polygon']]),50.2,-17)for w in json.loads(sec)['windows']])
ddr=[q['core'].buffer(q['radius']+.5,quad_segs=64)for q in cu if q['kind']!='pour'and(q['net'].startswith('DDR_')or q['net'].startswith('VREF')or q['net']=='VDDS_DDR')];protected=protected.union(unary_union(ddr))
for q in new:
 for u,v in zip(q['route'],q['route'][1:]):assert not LineString([(u['x'],u['y']),(v['x'],v['y'])]).buffer(u['width']/2).intersects(protected),(q['pcb_trace_id'],'protected')
historicalTieReview=[dict(id=q['pcb_trace_id'],net=q['net_name'],historicalBoxCopperAreaMm2=unary_union([LineString([(u['x'],u['y']),(v['x'],v['y'])]).buffer(u['width']/2)for u,v in zip(q['route'],q['route'][1:])]).intersection(historicalBox).area)for q in new]
receipts=[]
def ring(points):return dict(vertices=[dict(x=float(x),y=float(y))for x,y in list(points)[:-1]],edges=[])
for pid,cutlist in cutters.items():
 assert pid not in ['m_pour_2923','m_pour_2924','m_pour_2925'];q=rmap[pid];old=byid[pid]['core'];newg=old.difference(unary_union(cutlist));removed=old.difference(newg)
 assert newg.geom_type=='Polygon' and newg.is_valid and not newg.is_empty,(pid,newg.geom_type)
 assert not removed.intersects(protected)and not removed.intersects(historicalBox),(pid,'protected cut')
 assert newg.difference(old).area<1e-10
 before=H(C(q));q['brep_shape']=dict(outer_ring=ring(newg.exterior.coords),inner_rings=[ring(h.coords)for h in newg.interiors]);receipts.append(dict(id=pid,net=q['net_name'],layer=q['layer'],beforeSha256=before,afterSha256=H(C(q)),removedAreaMm2=removed.area,addedAreaMm2=newg.difference(old).area,protectedIntersectionAreaMm2=removed.intersection(protected).area))
# rows carries references to rmap (except removed originals), so pour edits propagate.
assert [q for q in original if q['type']in ['pcb_via','pcb_hole','pcb_plated_hole','pcb_board']]==[q for q in rows if q['type']in ['pcb_via','pcb_hole','pcb_plated_hole','pcb_board']]
b=(json.dumps(rows,separators=(',',':'))+'\n').encode()
if a.verify_existing:
 assert (a.output/'candidate.circuit.json').read_bytes()==b,'Reproduction differs from retained native bytes'
else:
 assert not a.output.exists();a.output.mkdir(parents=True);(a.output/'candidate.circuit.json').write_bytes(b);(a.output/'candidate.circuit.json.gz').write_bytes(gzip.compress(b,mtime=0))
receipt=dict(scope=__doc__,producerSha256=H(Path(__file__).read_bytes()),inputNativeSha256=H(raw),outputNativeSha256=H(b),routeProposalSha256=H(a.routeProposal.read_bytes()),reroute=rp,ties=ties,pourCuts=receipts,historicalBoxTieReview=historicalTieReview,historicalBoxFreezePassed=False,historicalBoxScope='Explicit local foreign-net passive ECO inside legacy broad box; actualDDR+.5 and all436secondary windows remain hard exclusions. Requires independent ECO/source/export review, never a legacy freeze pass.',noNewHolesOrVias=True,allOriginalHolesViasBoardUnchanged=True,sourceLogicalConnectivityUnchanged=True,fullConnectivityPassed=False,fullFabCamPassed=False,manufacturingHold=True)
receipt['portableReplayByteIdentical']=a.verify_existing
(a.output/('portable-replay-receipt.json'if a.verify_existing else'local-copper-receipt.json')).write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(dict(nativeSha256=H(b),pourCuts=receipts,ties=len(ties),portableReplayByteIdentical=a.verify_existing,manufacturingHold=True)))
