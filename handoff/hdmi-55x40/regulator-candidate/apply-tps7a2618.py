#!/usr/bin/env python3
"""Exact-input engineering candidate: replace LDO and ground required TPS pin 5."""
import argparse,json,gzip,hashlib,pathlib
p=argparse.ArgumentParser();p.add_argument('input',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args()
raw=a.input.read_bytes();raw=gzip.decompress(raw) if a.input.suffix=='.gz' else raw
assert hashlib.sha256(raw).hexdigest() in {'957df71c175f9c67d2dd97b512df4e80b8bfc953c6a9f40359ce383131d4fbd8','850e9f8cc33b0cdf3b561b5e075b5fe397d9cb824be2870e47b9d67b235aee33','5f0dbdccd268ae7019fff969cc395c500adc8f9d9bc7bdc8e57471a0b83cc53e'}
b=json.loads(raw)
assert not any(r.get('source_trace_id')=='source_trace_tps7a26_pin5_gnd' or r.get('pcb_trace_id')=='pcb_trace_tps7a26_pin5_gnd' for r in b)
c=next(r for r in b if r['type']=='source_component' and r.get('name')=='U_GPIO_1V8');assert c['manufacturer_part_number']=='TLV75518PDRVR';c['manufacturer_part_number']='TPS7A2618DRVR';c.pop('supplier_part_numbers',None)
ports={r['pin_number']:r for r in b if r['type']=='source_port' and r.get('source_component_id')==c['source_component_id']};key=ports[7]['subcircuit_connectivity_map_key'];ports[5]['subcircuit_connectivity_map_key']=key
for number,label in [(3,'PG'),(5,'GND')]:
 ports[number]['name']=label
 ports[number]['port_hints']=list(dict.fromkeys(ports[number]['port_hints']+[label]))
pcbports={r['pcb_port_id']:r for r in b if r['type']=='pcb_port' and r.get('source_port_id') in [ports[5]['source_port_id'],ports[7]['source_port_id']]}
pads={pcbports[r['pcb_port_id']]['source_port_id']:r for r in b if r['type']=='pcb_smtpad' and r.get('pcb_port_id') in pcbports}
assert (pads[ports[5]['source_port_id']]['x'],pads[ports[5]['source_port_id']]['y'])==(-4.8249999999999975,-16.9)
assert (pads[ports[7]['source_port_id']]['x'],pads[ports[7]['source_port_id']]['y'])==(-5.799999999999997,-16.9)
net=next(r['source_net_id'] for r in b if r['type']=='source_net' and r['name']=='GND')
b.append(dict(type='source_trace',source_trace_id='source_trace_tps7a26_pin5_gnd',connected_source_port_ids=[ports[5]['source_port_id'],ports[7]['source_port_id']],connected_source_net_ids=[net],subcircuit_connectivity_map_key=key,subcircuit_id=ports[7]['subcircuit_id']))
b.append(dict(type='pcb_trace',pcb_trace_id='pcb_trace_tps7a26_pin5_gnd',source_trace_id='source_trace_tps7a26_pin5_gnd',net_name='GND',route=[dict(route_type='wire',x=x,y=-16.9,width=.2,layer='top') for x in [-4.8249999999999975,-5.799999999999997]],subcircuit_id=ports[7]['subcircuit_id'],pcb_group_id='pcb_group_0'))
result=json.dumps(b,separators=(',',':')).encode();a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_bytes(gzip.compress(result,mtime=0) if a.output.suffix=='.gz' else result)
print(json.dumps(dict(nativeInputSha256=hashlib.sha256(raw).hexdigest(),candidateSha256=hashlib.sha256(result).hexdigest(),addedTraceWidthMm=.2,sourceMpn='TPS7A2618DRVR',supplierCode=None,manufacturingHold=True)))
