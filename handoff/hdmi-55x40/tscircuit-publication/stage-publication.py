from pathlib import Path
import json,gzip,base64,hashlib,copy,zipfile,argparse
a=argparse.ArgumentParser();a.add_argument('--repo',type=Path,required=True);a.add_argument('--native',type=Path,required=True);a.add_argument('--destination',type=Path,required=True);a.add_argument('--verify-against',type=Path);opts=a.parse_args();R=opts.repo.resolve();O=R/'handoff/hdmi-55x40/prototype-order';D=opts.destination.resolve();D.mkdir(exist_ok=True) if not opts.verify_against else None;H=lambda b:hashlib.sha256(b).hexdigest()
raw=gzip.decompress(opts.native.read_bytes());assert H(raw)=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6';native=json.loads(raw);qualified=json.loads((O/'evidence/rotation-fix/qualified-input.json').read_bytes());by={x[x['type']+'_id']:x for x in qualified};fitted={x['source_component_id']for x in qualified if x['type']=='pcb_component'};published=copy.deepcopy(native)
for i,x in enumerate(published):
 if x['type']in ['source_component','pcb_component'] and x.get(x['type']+'_id')in by:published[i]=copy.deepcopy(by[x[x['type']+'_id']])
 elif x['type']=='pcb_component':x['do_not_place']=True
# All physical/copper/source-connectivity records are unchanged; only source supply identity and PC assembly metadata differ.
for old,new in zip(native,published):
 if old['type']=='pcb_component':assert {k:v for k,v in old.items()if k not in ['pin1_location','supplier_pin1_location_map','do_not_place']}=={k:v for k,v in new.items()if k not in ['pin1_location','supplier_pin1_location_map','do_not_place']}
 elif old['type']=='source_component':assert {k:v for k,v in old.items()if k not in ['manufacturer_part_number','supplier_part_numbers']}=={k:v for k,v in new.items()if k not in ['manufacturer_part_number','supplier_part_numbers']}
 else:assert old==new
layout=(json.dumps(published,separators=(',',':'))+'\n').encode();packet=(O/'single-board/MS7210-CM4-55x40-prototype-order.zip').read_bytes();assert H(packet)=='f266df373f5094e7bb55c7d493d82028f52f020059695877744adc1657033898';manifest=dict(version='0.9.4-hdmi-order',package='abse/am3354-ddr3-module',gitCommit='31eff7c764dc04bf3c8745ff1b0b40b8ec220fc9',originalNativeSha256=H(raw),publicationCircuitSha256=H(layout),physicalGeometryAndFunctionalNetRecordsUnchanged=True,assemblyMetadataOnly=True,strictSupplierPlacements=264,manufacturerNonpolarExceptions=1,artifactFiles={n:dict(bytes=(O/'single-board'/n).stat().st_size,sha256=H((O/'single-board'/n).read_bytes()))for n in ['MS7210-CM4-55x40-prototype-order.zip','MS7210-CM4-55x40-gerbers.zip','BOM.csv','CPL.csv']},transport={})
def emit(name,data):
 if opts.verify_against:
  assert (opts.verify_against/name).read_bytes()==data, 'Replay mismatch '+name
 else:(D/name).write_bytes(data)
for label,data in [('layout',layout),('order',packet)]:
 packed=base64.b64encode(gzip.compress(data,mtime=0)).decode();names=[]
 for i,start in enumerate(range(0,len(packed),1400000)):
  name=f'{label}-{i:02}.json';emit(name,(json.dumps(packed[start:start+1400000])+'\n').encode());names.append(name)
 manifest['transport'][label]=dict(chunks=names,sha256=H(data),bytes=len(data))
emit('publish-manifest.json',(json.dumps(manifest,indent=2)+'\n').encode())

# Standalone publication templates and deterministic preview assets accompany this producer.
import shutil
for name in ['restore-full.ts','make-static.ts','checked-downloads.js','site-template.html','README.md','tscircuit.config.json','package.json']:
 emit(name,(Path(__file__).resolve().parent/'source'/name).read_bytes())
for side in ['top','bottom']:
 image=(Path(__file__).resolve().parent/'assets'/f'preview-{side}.png').read_bytes()
 emit(f'preview-{side}.json',(json.dumps(dict(base64=base64.b64encode(image).decode(),sha256=H(image)),separators=(',',':'))+'\n').encode())

print(json.dumps(dict(passed=True,version=manifest['version'],publicationCircuitSha256=H(layout),orderSha256=H(packet),sourceFileCount=28,verifyAgainst=str(opts.verify_against) if opts.verify_against else None)))
