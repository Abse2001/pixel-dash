#!/usr/bin/env python3
"""Synthetic geometric rejection controls; never manufactures a board qualification result."""
import copy,json
from pathlib import Path
from shapely.geometry import Point,Polygon,box
from local_pour_subtraction import subtract
from via_diagnostic_geometry import SHA,pour

def record(poly):return dict(type='pcb_copper_pour',pcb_copper_pour_id='fixture',net_name='GND',layer='bottom',unchangedSentinel={'value':7},brep_shape=dict(outer_ring=dict(vertices=[dict(x=x,y=y)for x,y in list(poly.exterior.coords)[:-1]]),inner_rings=[]))
q=record(box(-1,-1,1,1));original=copy.deepcopy(q);good=Point(0,0).buffer(.276,quad_segs=128);out,receipt=subtract(q,[good],[],'_fixture');assert q==original and len(out)==1 and out[0]['unchangedSentinel']==q['unchangedSentinel'];assert out[0]['brep_shape']['outer_ring']==q['brep_shape']['outer_ring'];assert abs(pour(out[0]).area-(4-good.area))<1e-10;controls={}
for label,cutters,regions in [('empty-cutter',[Polygon()],[]),('nonfinite-cutter',[Point(float('nan'),0)],[]),('empty-genuine-cut',[Point(5,5).buffer(.1)],[]),('protected-intersection',[good],[dict(name='protected fixture',layer=None,geometry=box(-.1,-.1,.1,.1))])]:
 try:subtract(q,cutters,regions,'_fixture')
 except(AssertionError,ValueError):controls[label]=True
 else:controls[label]=False
assert all(controls.values())and q==original;zero=dict(type='pcb_copper_pour',pcb_copper_pour_id='zero',net_name='GND',layer='bottom',brep_shape=dict(outer_ring=dict(vertices=[dict(x=0.,y=0.),dict(x=1.,y=0.),dict(x=2.,y=0.)]),inner_rings=[]));z,rr=subtract(zero,[good],[],'_fixture');assert z==[zero]and rr['zeroAreaOriginalByteFieldPreserved'];bar=record(box(-.1,-1,.1,1));parts,rp=subtract(bar,[good],[],'_fixture');assert len(parts)==2 and rp['addedAreaMm2']<1e-12;report=dict(scope=__doc__,producerSha256=SHA(Path(__file__).read_bytes()),helperSha256=SHA(Path(__file__).with_name('local_pour_subtraction.py').read_bytes()),negativeControlsRejected=controls,positiveInteriorCutAndUnchangedOuterFields=True,failedOperationsDoNotMutateInput=True,originalZeroAreaRecordByteFieldIdentity=True,splitPiecesPreserveSubtractiveUnionAndMetadata=True,passed=True,notBoardQualification=True);Path('/workspace/hdmi-local-pour-subtraction-controls.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
