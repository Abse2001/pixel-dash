"""Verify the explicitly approved two-connector paste policy, including actual CAM.

The 2e-6 mm limit covers serialized Gerber coordinate precision only; it is not
an assembly process tolerance or approval. Exact native dimensions remain fixed.
"""
import argparse,gzip,hashlib,json,sys
from pathlib import Path
from shapely.geometry import box

H=lambda b:hashlib.sha256(b).hexdigest()
p=argparse.ArgumentParser();p.add_argument('--native',type=Path,required=True);p.add_argument('--expected-native-sha256',required=True);p.add_argument('--archive',type=Path,required=True);p.add_argument('--cam-helper',type=Path,required=True);p.add_argument('--expected-helper-sha256',required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
b=a.native.read_bytes();b=gzip.decompress(b) if a.native.suffix=='.gz' else b
assert H(b)==a.expected_native_sha256,'native digest mismatch'
assert H(a.cam_helper.read_bytes())==a.expected_helper_sha256,'CAM helper digest mismatch'
import importlib.util
spec=importlib.util.spec_from_file_location('connector_ddr_cam',a.cam_helper);cam=importlib.util.module_from_spec(spec);spec.loader.exec_module(cam)
rows=json.loads(b);src={x['source_component_id']:x for x in rows if x['type']=='source_component'};pcs={x['pcb_component_id']:src[x['source_component_id']]['name'] for x in rows if x['type']=='pcb_component'};ports={x['pcb_port_id']:x['source_port_id'] for x in rows if x['type']=='pcb_port'};pins={x['source_port_id']:x.get('pin_number') for x in rows if x['type']=='source_port'}
pads={x['pcb_smtpad_id']:x for x in rows if x['type']=='pcb_smtpad'};paste={};fail=[]
for x in rows:
 if x['type']=='pcb_solder_paste' and pcs.get(x.get('pcb_component_id')) in ('J1','J2'):
  k=x.get('pcb_smtpad_id');assert k not in paste,'duplicate connector paste';paste[k]=x
actual=cam.artwork(a.archive,'B_Paste.gbr');checks=[];seen=set();precision=2e-6
for k,pad in pads.items():
 ref=pcs.get(pad.get('pcb_component_id'))
 if ref not in ('J1','J2'):continue
 pin=pins.get(ports.get(pad.get('pcb_port_id')))
 if not isinstance(pin,int) or not 1<=pin<=100:continue
 key=(ref,pin);assert key not in seen;seen.add(key);x=paste.get(k);errors=[]
 if pad.get('shape')!='rect' or pad.get('layer')!='bottom' or abs(pad['width']-.250)>1e-12 or abs(pad['height']-.660)>1e-12:errors.append('land contract')
 if x is None:errors.append('missing paste')
 elif any(abs(x.get(n,float('inf'))-v)>1e-12 for n,v in [('x',pad['x']),('y',pad['y']),('width',.224),('height',.590)]) or x.get('shape')!='rect' or x.get('layer')!='bottom':errors.append('native aperture contract')
 # Connector pitch isolates each pin inside its own exact copper land window.
 g=actual.intersection(box(pad['x']-.125,pad['y']-.330,pad['x']+.125,pad['y']+.330));bounds=g.bounds
 if g.is_empty:errors.append('missing actual CAM aperture');w=h=area=0
 else:
  w=bounds[2]-bounds[0];h=bounds[3]-bounds[1];area=g.area
  if abs(w-.224)>precision or abs(h-.590)>precision or abs(area-.224*.590)>precision*(.224+.590+precision) or abs(g.centroid.x-pad['x'])>precision or abs(g.centroid.y-pad['y'])>precision:errors.append('actual CAM aperture dimensions/area/center')
 checks.append({'reference':ref,'pin':pin,'padId':k,'camWidthMm':w,'camHeightMm':h,'camAreaMm2':area,'camPasteToLandAreaRatio':area/(.250*.660),'errors':errors})
 if errors:fail.append({'reference':ref,'pin':pin,'errors':errors})
assert seen=={(ref,pin) for ref in ('J1','J2') for pin in range(1,101)},'connector pin coverage'
out={'passed':not fail,'nativeSha256':H(b),'archiveSha256':H(a.archive.read_bytes()),'checkerSha256':H(Path(__file__).read_bytes()),'camHelperSha256':a.expected_helper_sha256,'policy':'Approved J1/J2 .224 x .590 mm rectangular paste on .250 x .660 mm lands','expectedAreaRatio':(.224*.590)/(.250*.660),'coordinateSerializationToleranceMm':precision,'fabricationProcessQualified':False,'manufacturingApproval':False,'checkedPins':len(checks),'failures':fail,'pins':checks};a.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k!='pins'}));sys.exit(0 if out['passed'] else 1)
