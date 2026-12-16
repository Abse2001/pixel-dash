#!/usr/bin/env python3
"""Independent static native/context/XML audit. No solver or native writes."""
import argparse,collections,gzip,hashlib,json,math,pathlib,xml.etree.ElementTree as E
from shapely.geometry import shape,Polygon,LineString,Point,box
from shapely.ops import unary_union
p=argparse.ArgumentParser();p.add_argument('model',type=pathlib.Path);p.add_argument('context',type=pathlib.Path);p.add_argument('native',type=pathlib.Path);p.add_argument('helper',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
sha=lambda b:hashlib.sha256(b).hexdigest();canon=lambda q:json.dumps(q,sort_keys=True,separators=(',',':')).encode()
r=json.loads((a.model/'receipt.json').read_bytes());cr=gzip.decompress(a.context.read_bytes());c=json.loads(cr);nr=gzip.decompress(a.native.read_bytes());native=json.loads(nr)
assert sha(nr)==r['nativeSha256']=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6';assert sha(cr)==r['contextSha256'];assert sha(a.helper.read_bytes())==c['padGeometryHelperSha256'];scope={'__file__':str(a.helper)};exec(compile(a.helper.read_bytes(),str(a.helper),'exec'),scope);padpoly=scope['smtpad_polygon']
byid={q[q['type']+'_id']:q for q in native if q['type']+'_id' in q};source={q['source_port_id']:q for q in native if q['type']=='source_port'};pcb={q['pcb_port_id']:q for q in native if q['type']=='pcb_port'};netkeys=collections.defaultdict(set)
for q in native:
 if q.get('net_name') and q.get('subcircuit_connectivity_map_key'):netkeys[q['subcircuit_connectivity_map_key']].add(q['net_name'])
assert all(len(v)==1 for v in netkeys.values());netkeys={k:next(iter(v)) for k,v in netkeys.items()};nativeGroups=collections.defaultdict(list);contextGroups=collections.defaultdict(list);layerGroups=collections.defaultdict(list)
for q in native:
 t=q['type'];ident=q.get(t+'_id')
 if t=='pcb_smtpad':
  port=pcb.get(q.get('pcb_port_id'));sp=source[port['source_port_id']] if port else None;net=netkeys.get(sp.get('subcircuit_connectivity_map_key'),'UNRESOLVED:'+sp['source_port_id']) if sp else 'UNBOUND:'+ident;nativeGroups[(ident,q['layer'],net)].append(padpoly(q,quad_segs=32))
 elif t=='pcb_trace':
  for u,v in zip(q['route'],q['route'][1:]):
   if u['route_type']==v['route_type']=='wire' and u['layer']==v['layer'] and (u['x'],u['y'])!=(v['x'],v['y']):nativeGroups[(ident,u['layer'],q['net_name'])].append(LineString([(u['x'],u['y']),(v['x'],v['y'])]).buffer(u['width']/2,quad_segs=32))
 elif t=='pcb_via':
  g=Point(q['x'],q['y']).buffer(q['outer_diameter']/2,quad_segs=32).difference(Point(q['x'],q['y']).buffer(q['hole_diameter']/2,quad_segs=32))
  for ly in q['layers']:nativeGroups[(ident,ly,q['net_name'])].append(g)
 elif t=='pcb_copper_pour':
  b=q['brep_shape'];g=Polygon([(v['x'],v['y']) for v in b['outer_ring']['vertices']], [[(v['x'],v['y']) for v in ring['vertices']] for ring in b['inner_rings']])
  if not g.is_empty and g.area>0:nativeGroups[(ident,q['layer'],q['net_name'])].append(g)
for q in c['allLayerConductorContext']:
 ident=q['nativeRecordId'];assert sha(canon(byid[ident]))==q['nativeRecordSha256'];g=shape(q['polygon']);contextGroups[(ident,q['layer'],q['net'])].append(g);layerGroups[(q['layer'],q['net'])].append(g)
assert set(nativeGroups)==set(contextGroups)
maxNativeDelta=0
for k,gs in nativeGroups.items():
 assert len(gs)==len(contextGroups[k]);d=unary_union(gs).symmetric_difference(unary_union(contextGroups[k])).area;assert d<1e-9,(k,d);maxNativeDelta=max(maxNativeDelta,d)
assert len(c['terminals'])==16
for q in c['terminals']:
 for field,kind in [('sourcePort','source_port'),('pcbPort','pcb_port'),('smtpad','pcb_smtpad')]:assert q[field]==byid[q[field][kind+'_id']]
assert c['viasWithNativeLandAndHoleDimensions']==[q for q in native if q['type']=='pcb_via'];assert len(c['viasWithNativeLandAndHoleDimensions'])==1027
actual={};props={};grids={};fd=None;zs=[.4987,.3742,.109,-.109,-.3742,-.4987];ts=[.035,.0152,.0152,.0152,.0152,.035];lys=['top','inner1','inner2','inner3','inner4','bottom'];layerProof=[]
with gzip.open(a.model/'deck.xml.gz','rb') as f:
 for ev,q in E.iterparse(f,events=['end']):
  name=q.get('Name')
  if q.tag=='RectilinearGrid':
   assert q.get('DeltaUnit')=='.001';grids={k:[float(v) for v in q.find(k+'Lines').text.split(',')] for k in 'XYZ'};q.clear()
  elif q.tag=='FDTD':fd=E.fromstring(E.tostring(q));q.clear()
  elif name and q.find('Primitives') is not None:
   if name.startswith('cu_'):
    matches=[k for k in layerGroups if name=='cu_'+k[0]+'_'+k[1]];assert len(matches)==1;k=matches[0];gs=[]
    for poly in q.find('Primitives'):
     assert poly.tag=='LinPoly' and poly.get('NormDir')=='2';i=lys.index(k[0]);assert abs(float(poly.get('Elevation'))-(zs[i]-ts[i]/2))<1e-12 and abs(float(poly.get('Length'))-ts[i])<1e-12;gs.append(Polygon([(float(v.get('X1')),float(v.get('X2'))) for v in poly.findall('Vertex')]))
    assert q.tag=='Metal';g=unary_union(gs);delta=g.symmetric_difference(unary_union(layerGroups[k])).area;assert delta<1e-8,(k,delta);actual[k]=g;layerProof.append({'layer':k[0],'net':k[1],'polygons':len(gs),'differenceMm2':delta})
   else:props[name]=E.fromstring(E.tostring(q))
   q.clear()
assert set(actual)==set(layerGroups);assert fd.get('NumberOfTimesteps')=='1' and fd.get('endCriteria')=='1e-100';assert all(v=='PML_8' for v in fd.find('BoundaryCond').attrib.values());assert not any('dump' in q.tag.lower() for q in props.values())
# Independently hash actual XML without retaining another raw deck.
h=hashlib.sha256()
with gzip.open(a.model/'deck.xml.gz','rb') as f:
 for b in iter(lambda:f.read(1048576),b''):h.update(b)
assert h.hexdigest()==r['deckSha256'];dims=[len(grids[k]) for k in 'XYZ'];assert dims==r['mesh']['dimensions'];pml=[[grids[k][8],grids[k][-9]] for k in 'XYZ'];assert pml==r['pmlInnerBoxMm'];assert all(all(v>u for u,v in zip(grids[k],grids[k][1:])) for k in grids)
def coords(q):return [[float(q.find(n).get(k)) for k in 'XYZ'] for n in ['P1','P2']]
def overlap(a,b):return math.prod(max(0,min(a[1][k],b[1][k])-max(a[0][k],b[0][k])) for k in range(3))
def inPml(b):assert all(pml[k][0]<v<pml[k][1] for k in range(3) for v in [b[0][k],b[1][k]])
contacts=[];groundProof=[];unpinned=[];Rboxes=[]
for port in r['sourceAndReceiverPorts']:
 name=port['name'];ly=port['surfaceLayer'];axis=port['axis'];star=[(port['PxyMm'][k]+port['NxyMm'][k])/2 for k in range(2)];surface=.5162 if ly=='top' else -.5162;z=port['fixtureZmm'];tabboxes=props[name+'_raised_contacts'].findall('Primitives/Box');assert len(tabboxes)==2
 for leg,b in zip(['P','N'],tabboxes):
  lo,hi=coords(b);inPml([lo,hi]);xy=port[leg+'xyMm'];term=next(q for q in c['terminals'] if q['ref']==port['ref'] and q['net']=='HDMI0_'+port['lane']+'_'+leg);assert term['sourcePort']['source_port_id']==port[leg+'sourcePortId'] and term['pcbPort']['pcb_port_id']==port[leg+'pcbPortId'];pad=padpoly(term['smtpad'],quad_segs=32);foot=box(lo[0],lo[1],hi[0],hi[1]);outside=foot.difference(pad).area;foreign=sum(foot.intersection(g).area for (l,n),g in actual.items() if l==ly and n!=term['net']);assert outside<1e-10 and foreign<1e-10;assert abs(lo[2]-min(z,surface))<1e-12 and abs(hi[2]-max(z,surface))<1e-12
  rr=props[name+'_'+leg+'_R'];assert rr.tag=='LumpedElement' and float(rr.get('R'))==50 and rr.get('Caps')=='1' and int(rr.get('Direction'))==axis;rb=coords(rr.find('Primitives/Box'));Rboxes.append(rb)
  for k in range(3):
   for v in [lo[k],hi[k]]:
    if min(abs(x-v) for x in grids['XYZ'[k]])>1e-9:unpinned.append({'name':name,'leg':leg,'axis':'XYZ'[k],'edge':v})
  contacts.append({'name':name,'leg':leg,'pad':term['smtpad']['pcb_smtpad_id'],'outsideMm2':outside,'foreignMm2':foreign,'surfaceZmm':surface})
 anchor=port['groundAnchorPad'];assert anchor==byid[anchor['pcb_smtpad_id']];sp=source[pcb[anchor['pcb_port_id']]['source_port_id']];assert sp==port['groundAnchorSourcePort'] and netkeys[sp['subcircuit_connectivity_map_key']]=='GND';assert (sp['pin_number']==65 and sp['name']=='E_PAD') if port['side']=='source' else True
 gb=[coords(q) for q in props[name+'_virtual_local_GND_return'].findall('Primitives/Box')];assert len(gb)==4
 for b in gb:inPml(b)
 lo,hi=gb[-1];xy=port['groundContactXyMm'];assert all(abs(lo[k]-(xy[k]-.03))<1e-12 and abs(hi[k]-(xy[k]+.03))<1e-12 for k in range(2));assert abs(lo[2]-min(z,surface))<1e-12 and abs(hi[2]-max(z,surface))<1e-12;foot=box(lo[0],lo[1],hi[0],hi[1]);outside=foot.difference(padpoly(anchor,quad_segs=32)).area;foreign=sum(foot.intersection(g).area for (l,n),g in actual.items() if l==ly and n!='GND');assert outside<1e-10 and foreign<1e-10
 # Zero-thickness branch at its own star axis is intentional; require no positive-volume resistor bypass.
 assert gb[0][0][axis]==gb[0][1][axis]==star[axis]
 groundProof.append({'name':name,'pad':anchor['pcb_smtpad_id'],'pin':sp['pin_number'],'actualPostXy':xy,'outsideMm2':outside,'foreignMm2':foreign,'returnBoxes':gb})
for g in groundProof:
 for gb in g['returnBoxes']:
  assert all(overlap(gb,rb)<1e-15 for rb in Rboxes),(g['name'],'PEC intersects R volume')
assert len(Rboxes)==16 and len(contacts)==16 and len(groundProof)==8;assert len([k for k in props if k.startswith('source_excite_')])==2
viaBores=props['via_air_bores'].findall('Primitives/Cylinder');assert len(viaBores)==1027
for cy,v in zip(viaBores,c['viasWithNativeLandAndHoleDimensions']):
 lo,hi=coords(cy);assert abs(float(cy.get('Radius'))-v['hole_diameter']/2)<1e-12 and lo==[v['x'],v['y'],-.5162] and hi==[v['x'],v['y'],.5162]
steps={k:[v-u for u,v in zip(grids[k],grids[k][1:])] for k in grids};report={'nativeSha256':sha(nr),'contextSha256':sha(cr),'deckSha256':h.hexdigest(),'checkerSha256':sha(pathlib.Path(__file__).read_bytes()),'nativePrimitiveCount':sum(map(len,nativeGroups.values())),'nativeRecordLayerNetGroups':len(nativeGroups),'nativeContextMaxDifferenceMm2':maxNativeDelta,'serializedLayerNetCount':len(layerProof),'serializedCopperProjection':layerProof,'actualSignalPosts':contacts,'actualGroundPosts':groundProof,'actualResistors50ohm':len(Rboxes),'meshNodeDimensions':dims,'meshNodeProduct':math.prod(dims),'meshIntervalProduct':math.prod(v-1 for v in dims),'minimumStepsMm':{k:min(v) for k,v in steps.items()},'maximumStepsMm':{k:max(v) for k,v in steps.items()},'pmlInnerBoxMm':pml,'signalTabEdgesNotExactlyGridLines':unpinned,'allGeometricChecksPassed':True,'operatorStaircaseConnectivityPassed':False,'boardQualified':False,'scope':'Continuous serialized geometry only. Curved Cu is faceted using pinned helper. Off-RF .7mm and RF .125mm grid does not prove thin-feature/mesh/boundary convergence. Virtual EP returns are fixture parasitics; native operator port resistance/PEC alias proof and deembedding remain required.'};a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k not in ['serializedCopperProjection','actualGroundPosts','actualSignalPosts','signalTabEdgesNotExactlyGridLines']},indent=2));print('Unpinned tab edges:',len(unpinned))
