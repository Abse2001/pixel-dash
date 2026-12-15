#!/usr/bin/env python3
"""Authorized isolated four-via/antipad diagnostic; source/corridors never rebased. Connections follow separately."""
import copy,gzip,importlib.util,json,math,os
from pathlib import Path
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import unary_union
from via_diagnostic_geometry import SHA,model,pour,protection,assert_exterior,region_metrics,record_hash,PROTECTION_SHA
here=Path(__file__).resolve().parent;src=Path('/workspace/hdmi-adv-avc-fine-projection-v53');out=Path('/workspace/hdmi-adv-four-via-apertures-v54');assert os.statvfs('/workspace').f_bavail*os.statvfs('/workspace').f_frsize>2147483648;raw=gzip.decompress((src/'native-floorplan.circuit.json.gz').read_bytes());assert SHA(raw)=='4e555b14c6c867e55629eb037f6623fde0f904569cbb4573890322902b770790';r=json.loads(raw);before=copy.deepcopy(r);config=Path('/workspace/hdmi-rounded-copper/handoff/hdmi-55x40/avc-via-opportunity/joint-four-sites.json');conf=json.loads(config.read_bytes());assert SHA(config.read_bytes())=='1ee74bda6e4c7cec8c5a03afb1765bfa6a6707f710b23fb3e3ffdb5e5f047436';scope=Path('/workspace/hdmi-baseline/handoff/hdmi-55x40/protected-aperture-scope-review/joint-four-review.json');ss=json.loads(scope.read_bytes());assert ss['opportunityInputSha256']==SHA(config.read_bytes()) and ss['allFourSweptEnvelopesOutsideExistingRois'];assert ss['protectionInputSha256']==PROTECTION_SHA;assert conf['virtualAvc']['centerMm']==[-15.95,-15.45] and conf['retainedVia826Unchanged'];regions=protection(r,'/workspace/hdmi-adv-bulk1v8-bottom-v50/connectivity-r4/plan.json');ledger=json.loads(Path('/workspace/hdmi-baseline/source/pipeline/module/ddr/reference-revision.json').read_bytes());frozen_pours={q['id'] for q in ledger['nativeChanges'] if q['type']=='pcb_copper_pour'};via_index={q['pcb_via_id']:q for q in r if q['type']=='pcb_via'};sites=conf['sites'];assert set(sites)=={'m_via_813','m_via_817','m_via_870','m_via_935'};moved=[];cutters={};allowed={'m_pour_2930':'VDDS_DDR','m_pour_2968':'GND','m_pour_2986':'GND'}
for ident,site in sites.items():
 q=via_index[ident];old=copy.deepcopy(q);assert q['hole_diameter']==.15 and q['outer_diameter']==.25;assert q['net_name']==('SYSBOOT5' if ident=='m_via_870' else 'GND');x,y=site['centerMm'];assert abs(math.dist((q['x'],q['y']),(x,y))-site['distanceMm'])<1e-8;support=LineString([(q['x'],q['y']),(x,y)]).buffer(.3,quad_segs=128);rm=assert_exterior(support,regions);q['x'],q['y']=x,y;disc=Point(x,y).buffer(.276,quad_segs=128)
 for witness in site['foreignPourWitnesses']:
  pid=witness['id'];assert pid in allowed and witness['net']==allowed[pid] and pid not in frozen_pours;cutters.setdefault(pid,[]).append(disc)
 moved.append(dict(id=ident,old=old,new=copy.deepcopy(q),oldNewSwept300umRegionMetrics=rm,antipadRadiusMm=.276,nominalHoleToForeignCuMm=.2,nominalLandToForeignCuMm=.1,connectionsStillRequired=True))
assert via_index['m_via_826']==next(q for q in before if q.get('pcb_via_id')=='m_via_826');cuts=[];lookup={q['pcb_copper_pour_id']:q for q in r if q['type']=='pcb_copper_pour'}
for pid,discs in cutters.items():
 q=lookup[pid];old=copy.deepcopy(q);assert q['net_name']==allowed[pid];g=pour(q);u=unary_union(discs);removed=g.intersection(u);assert not removed.is_empty and math.isfinite(removed.area) and removed.area>0;rm=assert_exterior(removed,regions);outer=Polygon([(v['x'],v['y']) for v in q['brep_shape']['outer_ring']['vertices']]);expected=g.difference(u);assert expected.is_valid and expected.geom_type=='Polygon','A subtractive aperture split requires separate review';oldrings=[old['brep_shape']['outer_ring']]+old['brep_shape']['inner_rings'];oldvertices={(v['x'],v['y']):v for ring in oldrings for v in ring['vertices']};newpoints=[]
 def ring_record(ring,oldring=None):
  xy=list(ring.coords)[:-1]
  if oldring is not None:
   oldpoly=Polygon([(v['x'],v['y']) for v in oldring['vertices']])
   if Polygon(xy).equals(oldpoly):return copy.deepcopy(oldring)
  records=[]
  for x,y in xy:
   if (x,y) in oldvertices:records.append(copy.deepcopy(oldvertices[x,y]))
   else:assert Point(x,y).distance(u)<1e-8,'A new contour vertex escaped authorized aperture';records.append(dict(x=x,y=y));newpoints.append([x,y])
  # Retain the old start vertex when available; contour ordering is representation.
  if oldring and oldring['vertices']:
   first=(oldring['vertices'][0]['x'],oldring['vertices'][0]['y']);where=next((i for i,v in enumerate(records) if (v['x'],v['y'])==first),None)
   if where is not None:records=records[where:]+records[:where]
  result=copy.deepcopy(oldring) if oldring else {};result['vertices']=records;return result
 q['brep_shape']['outer_ring']=ring_record(expected.exterior,old['brep_shape']['outer_ring']);kept=[];affected=[];newinner=[]
 for ring in expected.interiors:
  poly=Polygon(ring);match=next((original for original in old['brep_shape']['inner_rings'] if poly.equals(Polygon([(v['x'],v['y']) for v in original['vertices']]))),None)
  if match is not None:kept.append(match);newinner.append(copy.deepcopy(match))
  else:newinner.append(ring_record(ring))
 affected=[z for z in old['brep_shape']['inner_rings'] if z not in kept];q['brep_shape']['inner_rings']=newinner;new=pour(q);assert new.is_valid and new.symmetric_difference(expected).area<1e-11;added=new.difference(g).area;changed=g.symmetric_difference(new);assert added<1e-12 and abs(changed.area-removed.area)<1e-10;assert changed.difference(u).area<1e-12
 cuts.append(dict(id=pid,net=q['net_name'],layer=q['layer'],oldRecordSha256=record_hash(old),newRecordSha256=record_hash(q),addedCopperAreaMm2=added,removedCopperAreaMm2=removed.area,symmetricDifferenceAreaMm2=changed.area,outerRingByteFieldsUnchanged=q['brep_shape']['outer_ring']==old['brep_shape']['outer_ring'],newContourVerticesOnlyOnAuthorizedApertures=True,newContourVertexCount=len(newpoints),localSetDifferenceNotImportedPlane=True,unaffectedHoleRecordsPreserved=len(kept),replacedTouchedHoleRecords=len(affected),regionMetrics=rm))
assert set(cutters)==set(allowed);assert [q for q in before if q['type'].startswith('source_')]==[q for q in r if q['type'].startswith('source_')];assert [q for q in before if q['type']=='pcb_trace']==[q for q in r if q['type']=='pcb_trace'];before_map={(q['type'],q.get(q['type']+'_id')):q for q in before};allowed_keys={('pcb_via',x) for x in sites}|{('pcb_copper_pour',x) for x in cutters}
for q in r:
 key=(q['type'],q.get(q['type']+'_id'))
 if key not in allowed_keys:assert q==before_map[key]
spec=importlib.util.spec_from_file_location('ddr',here.parents[2]/'source/pipeline/module/ddr/check-reference-revision.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.check(r);out.mkdir(exist_ok=False);b=json.dumps(r,separators=(',',':')).encode();(out/'native-floorplan.circuit.json.gz').write_bytes(gzip.compress(b,mtime=0));(out/'placed-pads.json').write_bytes((src/'placed-pads.json').read_bytes());spec=importlib.util.spec_from_file_location('delta',here.parent/'compact-circuit-delta.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);original=Path('/workspace/hdmi-exact/restored/layout-zero-clearance.circuit.json').read_bytes();patch=m.create(original,b);assert m.restore(original,patch)==b;(out/'candidate.delta.json.gz').write_bytes(gzip.compress(m.encode(patch),mtime=0));receipt=dict(inputProjectionSha256=SHA(raw),candidateSha256=SHA(b),producerSha256=SHA(Path(__file__).read_bytes()),geometryHelperSha256=SHA((here/'via_diagnostic_geometry.py').read_bytes()),siteConfigSha256=SHA(config.read_bytes()),independentScopeReviewSha256=SHA(scope.read_bytes()),protectionInputsSha256=PROTECTION_SHA,movedVias=moved,retainedVia826Unchanged=True,scopedPourChanges=cuts,allOtherNativeRowsUnchanged=True,sourceAndExistingTraceGeometryUnchanged=True,approved18RecordLedgerPassed=True,historicalModelGuardStillUnresolved=True,allOriginalReferencesAndGuardsUnchanged=True,oldAttachmentAndGroundConnectionsStillRequired=True,globalElectricalOrManufacturingApproval=False,fullNativeElectricalPassed=False,manufacturingHold=True);(out/'four-via-aperture-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(SHA(b),[(q['id'],q['symmetricDifferenceAreaMm2']) for q in cuts])
