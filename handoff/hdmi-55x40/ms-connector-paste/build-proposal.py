#!/usr/bin/env python3
"""Replay only the already reviewed connector-paste operation; no source/copper adoption."""
import argparse,copy,gzip,hashlib,json,runpy
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
C=lambda x:json.dumps(x,separators=(',',':')).encode()
p=argparse.ArgumentParser();p.add_argument('native',type=Path);p.add_argument('generator',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
raw=a.native.read_bytes();raw=gzip.decompress(raw)if raw[:2]==b'\x1f\x8b'else raw
assert H(raw)=='0358325dfe7f9a7a8fe83c2debec515e78fcc67b116538006375706b11b8f64a'
assert H(a.generator.read_bytes())=='a83616ce242e043e447d3fa5471f1cd248da83a8d1bd654dc519c338a5f22362'
b=json.loads(raw);after=copy.deepcopy(b);parts={q['name']:q for q in after if q['type']=='source_component'};pcs={q['source_component_id']:q for q in after if q['type']=='pcb_component'}
runpy.run_path(str(a.generator))['set_connector_paste'](after,parts,pcs)
changed=[(x,y)for x,y in zip(b,after)if x!=y];assert len(changed)==200 and len(after)==len(b)
for x,y in changed:
 assert x['type']==y['type']=='pcb_solder_paste'
 assert {k:v for k,v in x.items()if k not in ('width','height')}=={k:v for k,v in y.items()if k not in ('width','height')}
assert all(x==y for x,y in zip(b,after)if x['type']!='pcb_solder_paste')
out=C(after);a.output.mkdir(parents=True,exist_ok=True);(a.output/'candidate.circuit.json.gz').write_bytes(gzip.compress(out,mtime=0))
receipt={'parentNativeSha256':H(raw),'outputNativeSha256':H(out),'generatorSha256':H(a.generator.read_bytes()),'changedCount':200,'changedOnly':['pcb_solder_paste.width','pcb_solder_paste.height'],'allOtherRecordsByteEquivalent':True,'areaFraction':.224*.590/(.25*.660),'apertureMm':[.224,.590],'landMm':[.25,.660],'sourceOrCopperAdopted':False,'manufacturingApproval':False,'changedRecords':[{'id':x['pcb_solder_paste_id'],'before':x,'after':y}for x,y in changed]}
(a.output/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({k:v for k,v in receipt.items()if k!='changedRecords'}))
