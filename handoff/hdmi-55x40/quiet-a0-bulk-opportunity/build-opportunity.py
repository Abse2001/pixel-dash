#!/usr/bin/env python3
"""Separate single-cap projection; never edits authoritative quiet-PG inputs."""
import pathlib,json,hashlib
p=pathlib.Path(__file__).parent
raw=(p.parent/'adv-pg-candidate/quiet-pg.fragment.json').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='f077161f84cea6c7a5811306544279d8877699c554204113dad921be3551e321'
r=json.loads(raw);s=next(q for q in r if q['type']=='source_component' and q['name']=='C_ADV_STAR_A0');sid=s['source_component_id'];pc=next(q for q in r if q['type']=='pcb_component' and q['source_component_id']==sid);pid=pc['pcb_component_id'];ports={q['source_port_id'] for q in r if q['type']=='source_port' and q['source_component_id']==sid}
f=[q for q in r if q.get('source_component_id')==sid or q.get('pcb_component_id')==pid or q.get('source_port_id')in ports or q['type']=='source_net' or (q['type']=='source_trace' and any(t in ports for t in q['connected_source_port_ids']))]
for q in f:
 if q['type']=='pcb_component':q['center']['x']=13.4;q['footprint_origin']['x']=13.4
 if q.get('pcb_component_id')==pid and 'x'in q:q['x']-=2.
b=json.dumps(f,separators=(',',':')).encode();(p/'a0-only.fragment.json').write_bytes(b);(p/'retire-names.json').write_text('[]\n');print(hashlib.sha256(b).hexdigest())
