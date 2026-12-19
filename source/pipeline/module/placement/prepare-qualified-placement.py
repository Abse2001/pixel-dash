#!/usr/bin/env python3
"""Build metadata-only assembly input from exact native, reviewed supplier frames and BOM."""
import argparse,copy,csv,gzip,hashlib,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--native',type=Path,required=True);p.add_argument('--evidence',type=Path,required=True);p.add_argument('--published-module',type=Path,required=True);a=p.parse_args();d=a.evidence;order=d.parents[1];H=lambda b:hashlib.sha256(b).hexdigest();b=a.native.read_bytes();b=gzip.decompress(b)if b[:2]==b'\x1f\x8b'else b;native=H(b);assert native=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6';r=json.loads(b)
sources={x['source_component_id']:x for x in r if x['type']=='source_component'};pcs={sources[x['source_component_id']]['name']:x for x in r if x['type']=='pcb_component'};sc={x['name']:x for x in sources.values()};bom=list(csv.DictReader((order/'single-board/BOM.csv').open()));selected={ref:(row['Comment'],row['LCSC Part #'])for row in bom for ref in row['Designator'].split(',')};assert len(selected)==265
metadata=json.loads((d/'metadata/verified-metadata-overlay.json').read_bytes());overlay={x['reference']:x for x in metadata['components']};assert len(overlay)==264 and set(selected)-set(overlay)=={'R_CM4_3V3_FB2'}
contract=json.loads((d/'metadata/placements-contract.json').read_bytes());assert contract['nativeSha256']==native and len(contract['placements'])==265
out=[];bindings=[]
for ref in [x['name']for x in sources.values()if x['name']in selected]:
 originalSource=sc[ref];originalPc=pcs[ref];s=copy.deepcopy(originalSource);c=copy.deepcopy(originalPc);mpn,code=selected[ref]
 assert s.get('manufacturer_part_number')==mpn or(ref=='U_PMIC'and s.get('manufacturer_part_number')=='TPS65217DRSLR'and mpn=='TPS65217DRSLT')
 s['manufacturer_part_number']=mpn;s['supplier_part_numbers']={**s.get('supplier_part_numbers',{}),'jlcpcb':[code]}
 if ref in overlay:
  m=overlay[ref];assert c['pcb_component_id']==m['pcb_component_id'];c['pin1_location']=m['pin1_location'];c['supplier_pin1_location_map']=m['supplier_pin1_location_map'];assert c['supplier_pin1_location_map'].get('jlcpcb')
 else:c.pop('supplier_pin1_location_map',None)
 assert {k:v for k,v in c.items()if k not in ['pin1_location','supplier_pin1_location_map']}=={k:v for k,v in originalPc.items()if k not in ['pin1_location','supplier_pin1_location_map']}
 bindings.append(dict(ref=ref,originalSourceSha256=H(json.dumps(originalSource,sort_keys=True).encode()),originalPcbComponentSha256=H(json.dumps(originalPc,sort_keys=True).encode()),pcbGeometryAndRawRotationUnchanged=True,oldPin1=originalPc.get('pin1_location'),newPin1=c.get('pin1_location'),exactSelectedMpn=mpn,exactSupplierCode=code));out.extend([s,c])
assert len(out)==530
inputBytes=(json.dumps(out,indent=2)+'\n').encode();(d/'qualified-input.json').write_bytes(inputBytes)
land=json.loads((order/'evidence/import-audit/primary-land-arbitration.json').read_bytes());assert land['passed']and land['ARG02']['minimumCenteredTerminalCaptureMm']>=.099999
exception=dict(ref='R_CM4_3V3_FB2',exactMpn='ARG02BTC3601',supplierCode='C5137158',nonpolar180Equivalent=True,nativePadCaptureChecked=True,originalAxisRotationDeg=90,manufacturerPrimaryExceptionSha256=H((order/'evidence/import-audit/supplier/C5137158-manufacturer-exception.json').read_bytes()),actualSupplierCADAvailable=False,exportPolicy='Explicit manufacturer-backed nonpolar long-axis row; NOT supplier-verified rotation')
contract.update(qualifiedInputSha256=H(inputBytes),pnpPublishedModuleSha256=H(a.published_module.read_bytes()),manufacturerNonpolarExceptions=[exception],metadataOverlaySha256=H((d/'metadata/verified-metadata-overlay.json').read_bytes()),bomSha256=H((order/'single-board/BOM.csv').read_bytes()))
(d/'placement-contract.json').write_text(json.dumps(contract,indent=2)+'\n');(d/'native-binding.json').write_text(json.dumps(dict(nativeSha256=native,placements=265,componentGeometryAndRawAnglesUnchanged=True,allPhysicalRecordsNativeUnmodified=True,bindings=bindings),indent=2)+'\n');print(json.dumps(dict(nativeSha256=native,placements=265,strictSupplierMetadata=264,manufacturerNonpolarExceptions=1,qualifiedInputSha256=H(inputBytes)),indent=2))
