#!/usr/bin/env python3
"""Digest-bound component intent/nominal-value audit; no procurement, routing or qualification approval."""
import argparse,collections,gzip,hashlib,json,math,re
from pathlib import Path

def sha(b):return hashlib.sha256(b).hexdigest()
def nominal(value,kind):
 if isinstance(value,(float,int)):return float(value)
 unit={'capacitance':'F','inductance':'H','resistance':'ohm'}[kind]
 text=str(value).replace('µ','u').replace('Ω','ohm')
 pattern=r'^([0-9]+(?:\.[0-9]+)?)([pnumkM]?)(?:'+unit+r')(?:_[A-Za-z0-9_]+|[0-9.]+%)?$'
 m=re.fullmatch(pattern,text)
 if not m:raise ValueError('Unsupported explicit nominal '+kind+': '+text)
 return float(m[1])*{'':1,'p':1e-12,'n':1e-9,'u':1e-6,'m':1e-3,'k':1e3,'M':1e6}[m[2]]
def graph(rows):
 sources={q['name']:q for q in rows if q['type']=='source_component'};sourceids={q['source_component_id']:q['name'] for q in sources.values()};nets=collections.defaultdict(set)
 for q in rows:
  if q['type']=='source_net' and q.get('subcircuit_connectivity_map_key'):nets[q['subcircuit_connectivity_map_key']].add(q['name'])
  if q['type']=='pcb_trace' and q.get('subcircuit_connectivity_map_key'):nets[q['subcircuit_connectivity_map_key']].add(q['net_name'])
 assert all(len(v)==1 for v in nets.values()),'Ambiguous authored net key'
 ports=collections.defaultdict(dict)
 for q in rows:
  if q['type']=='source_port':
   n=nets.get(q.get('subcircuit_connectivity_map_key'),set());ports[sourceids[q['source_component_id']]][str(q['pin_number'])]={'name':q['name'],'net':next(iter(n)) if n else None,'id':q['source_port_id']}
 pcs={sourceids[q['source_component_id']]:q for q in rows if q['type']=='pcb_component'}
 return sources,ports,pcs
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('native',type=Path);p.add_argument('--expected-native-sha256',required=True);p.add_argument('--native-intent',type=Path);p.add_argument('--output',type=Path,required=True);a=p.parse_args();here=Path(__file__).resolve().parent;inputs=here/'inputs';contract=json.loads((inputs/'sha256.json').read_bytes())
 assert all(sha((inputs/n).read_bytes())==v for n,v in contract.items()),'Contract input hash mismatch'
 raw=a.native.read_bytes();raw=gzip.decompress(raw) if a.native.suffix=='.gz' else raw;assert sha(raw)==a.expected_native_sha256,'Native digest mismatch';rows=json.loads(raw);sources,ports,pcs=graph(rows);checks=[];findings=[];warnings=[]
 def check(ok,ref,kind,expected=None,actual=None):
  q={'ref':ref,'check':kind,'passed':bool(ok)}
  if not ok:q.update(expected=expected,actual=actual);findings.append(q)
  checks.append(q)
 # Compare actual source-record intent exports for fidelity only, not independent design validation.
 if a.native_intent:
  intent=json.loads(a.native_intent.read_bytes());assert intent['nativeSha256']==sha(raw)
  for comp in intent['components']:
   ref=comp['ref'];check(comp['sourceComponent']==sources.get(ref),ref,'Native intent source record equals actual native')
   actual={k:{'name':v['name'],'net':v['net'],'sourcePortId':v['id']} for k,v in ports[ref].items()};check(actual==comp['pins'],ref,'Native intent pin-set/net/port identity equals actual native')
 # Historical generic ADV intent is explicitly superseded for these power components.
 historical=json.loads((inputs/'historical-adv61-intent.json').read_bytes());superseded=['U_ADV_1V8','C_ADV_IN','C_ADV_OUT'];generic=[]
 for c in historical['components']:
  ref=c['ref']
  if ref in superseded:continue
  s=sources.get(ref);check(s is not None,ref,'Historical retained ADV component exists')
  if s is None:continue
  actual_pins={v['name']:v['net'] for v in ports[ref].values()};expected={k:v for k,v in c['pins'].items()};check(set(actual_pins)==set(expected),ref,'ADV source pin-name set equals historical contract',sorted(expected),sorted(actual_pins))
  for pin,net in expected.items():
   if net.startswith('NC_'):continue
   check(actual_pins.get(pin)==net,ref,'ADV authored source net '+pin,net,actual_pins.get(pin))
  kind=next((k for prefix,k in [('C_','capacitance'),('R_','resistance'),('L_','inductance')] if ref.startswith(prefix)),None)
  if kind:
   wanted=nominal(c['value'],kind)
   try:actual=nominal(s.get(kind),kind)
   except ValueError:actual=None
   check(actual is not None and math.isclose(actual,wanted,rel_tol=1e-12),ref,'Explicit ADV nominal '+kind,wanted,actual)
   generic.append(ref)
  else:check(s.get('manufacturer_part_number')==c['value'],ref,'Exact ADV IC MPN',c['value'],s.get('manufacturer_part_number'))
  if not s.get('manufacturer_part_number'):warnings.append({'ref':ref,'kind':'No exact MPN; generic nominal is not orderable BOM identity','value':c['value']})
  if ref not in pcs:warnings.append({'ref':ref,'kind':'No placed footprint/package can be validated'})
 # The newer63-component contract supersedes the generic61 input after3 removals/5 additions.
 current=json.loads((inputs/'current-adv63-intent.json').read_bytes())
 for c in current['components']:
  ref=c['ref'];s=sources.get(ref);check(s is not None,ref,'Current63 component exists')
  if s is None:continue
  expected=c['pins'];numeric=all(k.isdigit() for k in expected);actual={k if numeric else v['name']:v['net'] for k,v in ports[ref].items()}
  check(set(expected)==set(actual),ref,'Current63 pin set',sorted(expected),sorted(actual))
  for pin,net in expected.items():
   if not net.startswith('NC_'):check(actual.get(pin)==net,ref,'Current63 net '+pin,net,actual.get(pin))
  if s.get('manufacturer_part_number'):check(c['value']==s['manufacturer_part_number'],ref,'Current63 exact MPN',c['value'],s['manufacturer_part_number'])
 # Contract fragments are independently retained worker inputs, not inferred from current copper.
 cohort={}
 for label,file in [('aux23','aux-footprint-source-fragment.json'),('tlv5','tlv-fragment.json')]:
  expected=json.loads((inputs/file).read_bytes());es,ep,ec=graph(expected);cohort[label]=len(es)
  for ref,s in es.items():
   actual=sources.get(ref);check(actual is not None,ref,'Contract component exists')
   if actual is None:continue
   for key in ['manufacturer_part_number','ftype','capacitance','resistance','inductance']:
    wanted=s.get(key)
    if ref=='L_CM4_3V3_PRECISE':wanted={'ftype':'simple_inductor','inductance':.47e-6}.get(key,wanted)
    if wanted is not None:check(actual.get(key)==wanted,ref,'Contract source '+key,wanted,actual.get(key))
   expected_ports={k:{'name':v['name'],'net':v['net']} for k,v in ep[ref].items()};actual_ports={k:{'name':v['name'],'net':v['net']} for k,v in ports[ref].items()};check(expected_ports==actual_ports,ref,'Contract numeric/function/net pin set',expected_ports,actual_ports)
   pc=pcs.get(ref);check(pc is not None,ref,'Contract footprint placed')
   if pc:
    for key in ['width','height','layer']:check(pc.get(key)==ec[ref].get(key),ref,'Contract package envelope '+key,ec[ref].get(key),pc.get(key))
   if ref=='J_AUX_WIRE':warnings.append({'ref':ref,'kind':'CUSTOM hand-solder termination; not orderable factory component or qualified harness'})
 report={'historicalGenericIntentComponents':61,'currentAdvContractComponents':63,'scope':__doc__,'nativeSha256':sha(raw),'checkerSha256':sha(Path(__file__).read_bytes()),'inputSha256':contract,'nativeIntentSha256':sha(a.native_intent.read_bytes()) if a.native_intent else None,'nativeSourceComponents':len(sources),'contractCohorts':cohort,'supersededHistorical61References':superseded,'genericADVPassiveRefs':generic,'checkCount':len(checks),'failedChecks':findings,'warnings':warnings,'componentConsistencyPassed':not findings,'completeOrderableBomPassed':False,'manufacturingApproval':False,'limitations':['Native-intent fidelity is self-derived and does not independently validate electrical design.','Values are nominal; hot/bias/aging Ceff, ferrite impedance, inductor DCR/current/saturation and procurement remain separate.','No unit defaults accepted. Four generic ADV filters are declared10uH but no exact MPN/package is selected; never infer a ferrite from their designators.','AUX0.47uH TFM is a power inductor, not a ferrite bead; explicit type/value required.','No routing edits, full native DRC/CAM, physical validation or source availability inferred.']};a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k not in ['inputSha256','warnings','genericADVPassiveRefs']},indent=2));return bool(findings)
if __name__=='__main__':raise SystemExit(main())
