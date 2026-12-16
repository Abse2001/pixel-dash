#!/usr/bin/env python3
"""Finite official CM4IO footprint vs native header-array coordinate review."""
import argparse,csv,gzip,hashlib,io,json,re,urllib.request,zipfile
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--native',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--archive',type=Path);a=p.parse_args();o=a.output;o.mkdir(exist_ok=True,parents=True)
url='https://pip-assets.raspberrypi.com/categories/1210-design-files/documents/RP-008173-DS-1-CM4IO-KiCAD.zip'
b=a.archive.read_bytes() if a.archive else urllib.request.urlopen(url,timeout=30).read()
assert hashlib.sha256(b).hexdigest()=='5ea867e17968cb9c117fbce7a982ea395d66a6ee605253a9a0879483bbfcb0aa'
z=zipfile.ZipFile(io.BytesIO(b));member='CM4IO.pretty/Raspberry-Pi-4-Compute-Module.kicad_mod';s=z.read(member)
fp={int(n):(float(x),float(y)) for n,x,y in re.findall(rb'\(pad "(\d+)" smd rect \(at ([\-\d.]+) ([\-\d.]+)',s)}
assert set(fp)==set(range(1,201))
raw=gzip.decompress(a.native.read_bytes());assert hashlib.sha256(raw).hexdigest()=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6'
r=json.loads(raw);src={x['source_component_id']:x for x in r if x['type']=='source_component'};sp={x['source_port_id']:x for x in r if x['type']=='source_port'};pcs={src[x['source_component_id']]['name']:x for x in r if x['type']=='pcb_component'}
holes={(round(-float(y)-24,6),round(-float(x)+16.5,6))for x,y in re.findall(rb'\(pad "" np_thru_hole circle \(at ([\-\d.]+) ([\-\d.]+)',s)}
assert holes=={(round(x['x'],6),round(x['y'],6))for x in r if x['type']=='pcb_hole'}
rows=[]
for ref,offset in [('J1',0),('J2',100)]:
 c=pcs[ref];ports=[x for x in r if x['type']=='pcb_port'and x['pcb_component_id']==c['pcb_component_id']];assert len(ports)==100
 group=[fp[n+offset]for n in range(1,101)];kx=sum(x for x,y in group)/100;ky=sum(y for x,y in group)/100
 assert abs(-ky-24-c['center']['x'])<1e-8 and abs(-kx+16.5-c['center']['y'])<1e-8
 for q in ports:
  n=sp[q['source_port_id']]['pin_number'];kx,ky=fp[n+offset]
  # Official carrier F.Cu KiCad X-right/Y-down -> board-centered native X-right/Y-up.
  # This rigid rotation also matches all four mounting-hole centers and both connector centers.
  x,y=-ky-24,-kx+16.5
  assert abs(x-q['x'])<1e-8
  assert abs(abs(y-q['y'])-.185)<1e-8
  rows.append({'native_ref':ref,'native_local_pin':n,'official_CM4_number':n+offset,'official_kicad_x':kx,'official_kicad_y':ky,'official_carrier_pad_x_in_native_frame_mm':x,'official_carrier_pad_y_in_native_frame_mm':y,'native_plug_pad_x_mm':q['x'],'native_plug_pad_y_mm':q['y'],'longitudinal_delta_mm':x-q['x'],'transverse_receptacle_minus_plug_land_center_mm':y-q['y']})
with(o/'numbered-contact-comparison.csv').open('w',newline='')as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
report={'officialPortal':'https://pip.raspberrypi.com/categories/1210-design-files','archiveUrl':url,'archiveSha256':hashlib.sha256(b).hexdigest(),'member':member,'memberSha256':hashlib.sha256(s).hexdigest(),'nativeSha256':hashlib.sha256(raw).hexdigest(),'transformFromOfficialKiCadToNativeBoardTop':{'x':'-KiCadY - 24','y':'-KiCadX + 16.5'},'comparisonLabelConvention':'Native J1 local1..100 versus official1..100; native J2 local1..100 versus official101..200. This binds numbered-array orientation, not full electrical net-role equivalence.','all200LongitudinalIndexLocationsAgree':True,'sameConnectorCenterSeparationMm':33.92,'receptacleVersusPlugTransverseLandCenterDifferenceMm':.185,'landCentersIdentical':False,'actualSelectedCarrierInspected':False,'physicalHirosePlugMarkOrLibraryZeroEstablished':False,'manufacturingOrMatingApproval':False}
report['allFourMountingHolesAndBothHeaderCentersAgree']=True
(o/'numbering-review.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
