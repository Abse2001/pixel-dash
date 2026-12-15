#!/usr/bin/env python3
"""Synthetic controls only; writes no actual candidate and grants no component qualification."""
import argparse,copy,gzip,hashlib,importlib.util,json,math,subprocess,sys,tempfile
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('native',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args();here=Path(__file__).resolve().parent;tool=here/'audit-components.py';raw=gzip.decompress(a.native.read_bytes());assert hashlib.sha256(raw).hexdigest()=='136a9374bee67311f02f71611fd019f8b0cee349496c8da599ed05ed4b7a6e25';original=json.loads(raw)
# Synthetic component-only fixtures omit routing/pour geometry; never a full-native pass.
original=[({k:v for k,v in q.items() if k in ('type','pcb_trace_id','net_name','subcircuit_connectivity_map_key')} if q['type']=='pcb_trace' else q) for q in original if q['type'] in ('source_component','source_port','source_net','pcb_trace','pcb_component')];base=copy.deepcopy(original)
for q in base:
 if q['type']=='source_component' and q['name']=='L_CM4_3V3_PRECISE':q.update(ftype='simple_inductor',inductance=.47e-6)
def source(rows,name):return next(q for q in rows if q['type']=='source_component' and q['name']==name)
def pin(rows,ref,num):
 sid=source(rows,ref)['source_component_id'];return next(q for q in rows if q['type']=='source_port' and q['source_component_id']==sid and q['pin_number']==num)
cases=[('isolated-source-semantics-corrected',lambda r:None,None),('wrong-CFF-nominal',lambda r:source(r,'C_PRECISE_FF').update(capacitance=100e-9),'Contract source capacitance'),('wrong-feedback-resistance',lambda r:source(r,'R_PRECISE_FB_UP').update(resistance=110000),'Contract source resistance'),('wrong-exact-MPN',lambda r:source(r,'R_CARRIER_ILIM').update(manufacturer_part_number='GENERIC_105K'),'Contract source manufacturer_part_number'),('wrong-limiter-enable-net',lambda r:pin(r,'U_CARRIER_LIMIT',3).update(subcircuit_connectivity_map_key=pin(r,'U_CM4_3V3_PRECISE',6)['subcircuit_connectivity_map_key']),'Contract numeric/function/net pin set'),('ferrite-for-power-inductor',lambda r:source(r,'L_CM4_3V3_PRECISE').update(manufacturer_part_number='MPZ1005S900HT000',ftype='simple_chip',inductance=None),'Contract source manufacturer_part_number')];results=[]
with tempfile.TemporaryDirectory(prefix='component-controls-') as temp:
 for name,edit,expected in cases:
  rows=copy.deepcopy(base);edit(rows);b=json.dumps(rows,separators=(',',':')).encode();native=Path(temp)/'fixture.json.gz';native.write_bytes(gzip.compress(b,mtime=0));out=Path(temp)/'report.json';r=subprocess.run([sys.executable,str(tool),str(native),'--expected-native-sha256',hashlib.sha256(b).hexdigest(),'--output',str(out)],capture_output=True,text=True);q=json.loads(out.read_bytes())
  if expected:assert r.returncode==1 and any(x['check']==expected for x in q['failedChecks']),(name,q['failedChecks'])
  else:assert r.returncode==0 and not q['failedChecks']
  assert q['completeOrderableBomPassed'] is False and q['manufacturingApproval'] is False
  results.append({'test':name,'expectedExitCode':r.returncode,'syntheticFixtureOnly':True,'completeOrderableBomPassed':False,'manufacturingApproval':False})
spec=importlib.util.spec_from_file_location('audit',tool);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
assert math.isclose(m.nominal('1uF','capacitance'),1e-6,rel_tol=1e-12) and math.isclose(m.nominal('0.47uH','inductance'),.47e-6,rel_tol=1e-12)
for value,kind in [('ferrite_90ohm_at100MHz','inductance'),('unknown','capacitance'),('1uF1garbage','capacitance')]:
 try:m.nominal(value,kind)
 except ValueError:pass
 else:raise AssertionError('Unknown nominal accepted')
results.append({'test':'No capacitor/inductor default; unknown and ferrite-impedance-as-H rejected','passed':True,'syntheticFixtureOnly':True});a.output.write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results,indent=2))
