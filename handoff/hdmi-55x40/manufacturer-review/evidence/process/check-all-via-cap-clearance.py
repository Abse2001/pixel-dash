#!/usr/bin/env python3
"""Bounded nominal static check of proposed all-via cap envelope. No solver/export.
Usage: python check-all-via-cap-clearance.py NATIVE_GZ EXACT_CONTEXT_GZ OUTPUT_JSON
"""
import gzip,hashlib,json,sys
from pathlib import Path
from shapely.geometry import Point,box,shape
from shapely.strtree import STRtree
H=lambda b:hashlib.sha256(b).hexdigest()
nr=gzip.decompress(Path(sys.argv[1]).read_bytes());cr=gzip.decompress(Path(sys.argv[2]).read_bytes())
assert H(nr)=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6'
assert H(cr)=='3ef6c35a97954a011dcdc3f4c10eeee4eecfba746458b4d6007050f857cd3559'
native=json.loads(nr);vias=[v for v in native if v['type']=='pcb_via'];del native
ctx=json.loads(cr);assert ctx['nativeSha256']==H(nr);del nr,cr
rows=[r for r in ctx['allLayerConductorContext']if r['layer']in('top','bottom')];del ctx
polys=[shape(r['polygon'])for r in rows];tree=STRtree(polys);findings=[];minimum=None;facechecks=0;positivearea=[]
for v in vias:
 assert v['layers']==['top','inner1','inner2','inner3','inner4','bottom']
 center=Point(v['x'],v['y']);radius=v['outer_diameter']/2;bore=v['hole_diameter']/2
 assert 0<bore<radius and v['outer_diameter']in(.25,.3)
 # Same nominal outer envelope as the existing land; only its own bore is closed.
 # Broad query includes 0.25mm margin to measure nearest foreign copper locally.
 query=box(center.x-radius-.25,center.y-radius-.25,center.x+radius+.25,center.y+radius+.25)
 ids=tree.query(query)
 for face in('top','bottom'):
  facechecks+=1
  for i in ids:
   i=int(i);r=rows[i]
   if r['layer']!=face or r['net']==v['net_name']:continue
   # Exact analytic circle versus the retained context polygon: no cap-circle
   # tessellation can hide a contact at the nominal radius.
   distance=center.distance(polys[i]);clearance=distance-radius
   item={'viaId':v['pcb_via_id'],'layer':face,'net':v['net_name'],'foreignRecordId':r['nativeRecordId'],'foreignNet':r['net'],'capToForeignContextCuClearanceMm':clearance,'boreToForeignContextCuClearanceMm':distance-bore}
   if minimum is None or clearance<minimum['capToForeignContextCuClearanceMm']:minimum=item
   if clearance<=1e-9:findings.append(item)
   if clearance < -1e-9:positivearea.append(item)
report={'nativeSha256':'4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6','contextSha256':'3ef6c35a97954a011dcdc3f4c10eeee4eecfba746458b4d6007050f857cd3559','checkerSha256':H(Path(__file__).read_bytes()),'viaCount':len(vias),'proposedCapFaceChecks':facechecks,'contextOuterConductorPrimitives':len(rows),'capOuterDiametersEqualExistingNativeLandDiameters':True,'allCapDisksWithinExistingNominalLandOuterEnvelopeByConstruction':True,'foreignCapContactFindings':findings,'foreignPositivePenetrationFindings':positivearea,'nearestForeignContextCu':minimum,'passed':len(vias)==1027 and facechecks==2054 and not findings,'manufacturingApproval':False,'scope':'Nominal XY circle-versus-retained-exact-context-polygon static screen, top/bottom, all1027 vias/2054 hypothetical cap faces. Filling closes own bore within existing land outer envelope; cap thickness/Z, drill/plating tolerances, cap edge growth/registration, mask/planarity, actual manufactured continuity, stack and SI/RF/thermal behavior are not qualified. No native/CAM edits, stackup change, cap deck/solver or factory acceptance. Five near-tangent SMT classifications are not new hardware-defect claims.'}
Path(sys.argv[3]).write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
