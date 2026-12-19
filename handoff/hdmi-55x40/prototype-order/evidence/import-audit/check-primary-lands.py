#!/usr/bin/env python3
"""Bind bounded primary-land arbitration to exact native; no joint/thermal certification."""
import argparse,gzip,hashlib,json,math
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--native',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();b=a.native.read_bytes();b=gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b;H=lambda b:hashlib.sha256(b).hexdigest();assert H(b)=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6';r=json.loads(b)
s={x['source_component_id']:x['name'] for x in r if x['type']=='source_component'};c={s[x['source_component_id']]:x for x in r if x['type']=='pcb_component'};pp={x['pcb_port_id']:x for x in r if x['type']=='pcb_port'};sp={x['source_port_id']:x for x in r if x['type']=='source_port'}
def pads(ref):return {sp[pp[x['pcb_port_id']]['source_port_id']]['pin_number']:x for x in r if x['type']=='pcb_smtpad' and x['pcb_component_id']==c[ref]['pcb_component_id'] and x.get('pcb_port_id')}
def near(a,b):assert abs(a-b)<.0002,(a,b)
q=pads('Q_CARRIER_DISCHARGE');assert len(q)==3
for x in q.values():near(x['width'],.6);near(x['height'],.47)
near(abs(q[1]['y']-q[2]['y']),1.3);near(abs(q[1]['x']-q[3]['x']),1.9)
g=pads('U_CARRIER_DISCHARGE');assert len(g)==5
for x in g.values():assert sorted([round(x['width'],5),round(x['height'],5)])==[.4,.95]
pg=pads('U_CM4_PG1');assert len(pg)==6
for x in pg.values():near(x['width'],.6);near(x['height'],1.1)
near(abs(pg[1]['y']-pg[6]['y']),2.7);near(abs(pg[1]['x']-pg[2]['x']),.95)
# Centered radial terminal capture: physical span2.6..3.0, length.3..6;
# native lands centered +/-1.35 with length1.1. Placement tolerances not inferred.
capture=min(min(t,1.9)-max(t-l,.8) for t in [1.3,1.5] for l in [.3,.6]);near(capture,.3)
ep=pads('U_PMIC')[49];near(ep['width'],3.6);near(ep['height'],4.05);near(ep['x'],c['U_PMIC']['center']['x']);near(ep['y'],c['U_PMIC']['center']['y'])
arg=pads('R_CM4_3V3_FB2');assert len(arg)==2
for x in arg.values():near(x['width'],.54);near(x['height'],.565658)
d=abs(arg[1]['y']-arg[2]['y']);near(d,.865632);inner=d/2-.565658/2;outer=d/2+.565658/2
arg_capture=min(min(t,outer)-max(t-l,inner) for t in [.475,.525] for l in [.1,.3]);assert arg_capture>=.099999
out=dict(passed=True,nativeSha256=H(b),scope='Centered physical-land compatibility arbitration; no solder-yield, assembly tolerance or thermal certification',DMN=dict(nativeMatchesManufacturerSuggestedPattern=True,primarySha256='7fabd1b866a75a68c0d6bdd48c7c5bb47aaa7f048085a3ce483b8d8697f5981d',page=6),G04=dict(nativeMatchesTIRecommendedPadSizes=True,primarySha256='0b191e6446a4f9f6ccf64643836b2c9eb4846920ce3b08ea4b8dedc758bfb0b0'),PG1=dict(nativeRowMm=2.7,TIExampleRowMm=2.6,minimumCenteredRadialLeadCaptureMm=capture,primarySha256='b25476cfb25be6ec75733b5a468123cc01a57996e4d75981cef11523876b0c83',visuallyReviewedPages=[36,37]),PMIC=dict(actualNominalExposedMetalMm=[4.05,4.05],actualExposedMetalToleranceMm=.10,nativeCopperMm=[3.6,4.05],nativeCopperToNominalExposedMetalArea=3.6/4.05,supplierLandIsNotPhysicalExposedMetal=True,primarySha256='2de40c068b123c9dd77bee69d41164725df89c13e2b3c15719412d98f531d5e3',visuallyReviewedPages=[91,92,93],thermalQualificationPassed=False),ARG02=dict(exactSupplierCADAvailable=False,manufacturerCase='0402imperial',nativePadMm=[.54,.565658],nativePadCenterSpacingMm=d,minimumCenteredTerminalCaptureMm=arg_capture,nonpolar180Equivalent=True,manufacturerException='supplier/C5137158-manufacturer-exception.json'),copperChangeRequiredByTheseComparisons=False,physicalQualificationPassed=False)
a.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:out[k] for k in ['passed','nativeSha256','copperChangeRequiredByTheseComparisons','physicalQualificationPassed']}))
