"""Exact local subtractive BREP edits, retaining unaffected fields/vertices and original zero-area records."""
import copy,math
from shapely.geometry import Polygon,Point
from shapely.ops import unary_union
from via_diagnostic_geometry import pour,record_hash,assert_exterior

def subtract(q,cutters,regions,suffix):
 assert cutters and all(not z.is_empty and z.is_valid and all(math.isfinite(v)for v in z.bounds)for z in cutters),'Empty/nonfinite/invalid genuine cutter rejected'
 original=copy.deepcopy(q);g=pour(q)
 if g.is_empty or g.area==0:return [original],dict(id=q['pcb_copper_pour_id'],zeroAreaOriginalByteFieldPreserved=True,addedAreaMm2=0,removedAreaMm2=0)
 assert g.is_valid and all(math.isfinite(v)for v in g.bounds);u=unary_union(cutters);removed=g.intersection(u);assert not removed.is_empty and removed.area>0 and math.isfinite(removed.area),'Empty genuine positive-area cut rejected';metrics=assert_exterior(removed,regions);h=g.difference(u);assert h.is_valid and not h.is_empty;parts=[h]if h.geom_type=='Polygon'else list(h.geoms)if h.geom_type=='MultiPolygon'else[];assert parts;oldrings=[original['brep_shape']['outer_ring']]+original['brep_shape']['inner_rings'];vertices={(v['x'],v['y']):v for ring in oldrings for v in ring['vertices']};newcoords=[]
 def ring_record(ring):
  polygon=Polygon(ring)
  for old in oldrings:
   if polygon.equals(Polygon([(v['x'],v['y'])for v in old['vertices']])):return copy.deepcopy(old)
  coords=[]
  for x,y in list(ring.coords)[:-1]:
   if(x,y)in vertices:coords.append(copy.deepcopy(vertices[x,y]))
   else:assert Point(x,y).distance(u)<1e-8;coords.append(dict(x=x,y=y));newcoords.append([x,y])
  return dict(vertices=coords)
 result=[]
 for i,part in enumerate(sorted(parts,key=lambda z:(-z.area,z.bounds))):
  z=copy.deepcopy(original)
  if i:z['pcb_copper_pour_id']=original['pcb_copper_pour_id']+suffix+'_'+str(i)
  z['brep_shape']=dict(outer_ring=ring_record(part.exterior),inner_rings=[ring_record(ring)for ring in part.interiors]);result.append(z)
 actual=unary_union([pour(z)for z in result]);diff=g.symmetric_difference(actual);assert actual.difference(g).area<1e-12 and actual.symmetric_difference(h).area<1e-10 and abs(diff.area-removed.area)<1e-10 and diff.difference(u).area<1e-12
 return result,dict(id=original['pcb_copper_pour_id'],net=original['net_name'],layer=original['layer'],oldRecordSha256=record_hash(original),newRecordSha256=[record_hash(z)for z in result],addedAreaMm2=actual.difference(g).area,removedAreaMm2=removed.area,symmetricDifferenceAreaMm2=diff.area,resultPieceCount=len(result),newVerticesOnlyOnAuthorizedAperture=True,newVertexCount=len(newcoords),all438RemovedSupportMetrics=metrics)
