#!/usr/bin/env python3
"""All cross-component same-side body pairs; unknown envelopes fail, no native-bound fallback."""
import argparse,json,math
from pathlib import Path
from shapely.geometry import box
from shapely.affinity import rotate
from native_gate_common import body_catalog,canonical,digest,CATALOG_SHA256,PACKAGE_ENVELOPE_CONTRACTS_SHA256
p=argparse.ArgumentParser(description=__doc__);p.add_argument('native',type=Path);p.add_argument('output',type=Path);p.add_argument('--expected-native-sha256',required=True);a=p.parse_args();raw=a.native.read_bytes();sha=digest(raw);rows=json.loads(raw);catalog=body_catalog();sources={q['source_component_id']:q for q in rows if q['type']=='source_component'};known=[];unknown=[];excluded=[];fail=[];axis_failures=[];axis_checks=[];source_identity_failures=[];conditional_envelopes=[]
sp={(q["source_component_id"],str(q.get("pin_number"))):q for q in rows if q["type"]=="source_port"};pp={q["source_port_id"]:q for q in rows if q["type"]=="pcb_port" and q.get("source_port_id")}
if sha!=a.expected_native_sha256:raise ValueError('Native identity mismatch')
for c in rows:
 if c['type']!='pcb_component':continue
 s=sources[c['source_component_id']];sid=s['source_component_id'];name=s.get('name');sh=canonical(s);ch=canonical(c);anchor=catalog['archivedMetadataAnchors'].get(sid)
 if anchor and sh==anchor['sourceComponentSha256'] and ch==anchor['pcbComponentSha256']:excluded.append({'reference':name,'kind':'hash-bound archived trace-anchor metadata'});continue
 if any(q['sourceComponentId']==sid and q['sourceComponentSha256']==sh and q['pcbComponentSha256']==ch for q in catalog['reviewedUnpopulatedComponents']):excluded.append({'reference':name,'kind':'hash-bound reviewed unpopulated assembly record'});continue
 binding=catalog['byBaselineSource'].get(sid);entry=catalog['byMpn'].get(s.get('manufacturer_part_number'))
 if entry is None and binding and binding['sourceComponentSha256']==sh:entry=binding
 if entry is None:unknown.append({'reference':name,'sourceComponentId':sid,'exactMpn':s.get('manufacturer_part_number'),'reason':'No independently reviewed source/MPN body envelope'});continue
 if entry.get('expectedSourceFtype') and s.get('ftype')!=entry['expectedSourceFtype']:source_identity_failures.append({'reference':name,'reason':'Exact reviewed source ftype mismatch'})
 for field,expected in entry.get('expectedSourceValues',{}).items():
  value=s.get(field)
  if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value) or value!=expected:source_identity_failures.append({'reference':name,'reason':'Exact reviewed MPN/source nominal mismatch','field':field,'expected':expected,'actual':value})
 if entry.get('profileKind')=='conditional-package-occupied-envelope':conditional_envelopes.append({'reference':name,'sourceComponentSha256':sh,'exactMpn':s.get('manufacturer_part_number'),'contractId':entry['reviewedEnvelopeContractId'],'occupiedMaxMm':entry['bodyMaxMm'],'heightMaxMm':entry['heightMaxMm'],'incomingInspectionRequired':True,'incomingInspectionQualified':False,'manufacturerUniversalBodyMaximumClaim':False})
 w,h=entry['bodyMaxMm'];x,y=c['center']['x'],c['center']['y'];angle=c.get('rotation',0)
 if c.get('layer') not in ['top','bottom'] or not all(isinstance(v,(int,float)) and not isinstance(v,bool) and math.isfinite(v) for v in [w,h,x,y,angle]) or min(w,h)<=0:raise ValueError('Invalid reviewed envelope/placement: '+str(name))
 if entry.get('expectedSourcePinCount') is not None:
  actual_pins=[q for q in rows if q['type']=='source_port' and q['source_component_id']==sid]
  if len(actual_pins)!=entry['expectedSourcePinCount'] or sorted(str(q.get('pin_number')) for q in actual_pins)!=sorted(str(i) for i in range(1,entry['expectedSourcePinCount']+1)):axis_failures.append({'reference':name,'reason':'Reviewed exact source-pin cardinality mismatch','expected':entry['expectedSourcePinCount'],'actual':len(actual_pins)})
 if entry.get('axisRule'):
  rule=entry['axisRule']
  try:
   for pin,expected_name in rule.get('sourcePinNames',{}).items():
    if sp[(sid,str(pin))].get('name')!=expected_name:raise ValueError('Exact reviewed source pin-name mismatch')
   p1,p3=[pp[sp[(sid,str(pin))]['source_port_id']] for pin in rule['pinNumbers']];dx=p1['x']-p3['x'];dy=p1['y']-p3['y'];t=math.radians(-angle);local=[dx*math.cos(t)-dy*math.sin(t),dx*math.sin(t)+dy*math.cos(t)];norm=math.hypot(*local);wanted=rule['canonicalAxisDirection'];ok=norm>0 and all(abs(abs(v)/norm-abs(want))<=rule['axisSineTolerance'] for v,want in zip(local,wanted));item={'reference':name,'canonicalObservedPinRowDeltaMm':local,'canonicalExpectedAxisMagnitude':list(map(abs,wanted)),'observedPinDistanceMm':norm,'nominalPinDistanceMm':rule.get('nominalPinDistanceMm'),'nominalPitchErrorMm':norm-rule['nominalPinDistanceMm'] if rule.get('nominalPinDistanceMm') is not None else None,'passed':ok,'scope':'Body axis orientation only; pitch, polarity and CPL conformity remain separate'}
   axis_checks.append(item)
   if not ok:axis_failures.append(item)
  except (KeyError,ValueError,TypeError,ZeroDivisionError):axis_failures.append({'reference':name,'reason':'Reviewed body axes cannot be bound to actual source/PCB ports'})
 known.append((c['layer'],name,rotate(box(x-w/2,y-h/2,x+w/2,y+h/2),angle,origin=(x,y)),{'bodyMaxMm':[w,h],'bodyView':entry.get('bodyView','Previously reviewed conservative envelope; not a new manufacturer body claim'),'profileKind':entry.get('profileKind','reviewed-body-envelope'),'sourceComponentSha256':sh,'binding':'exact archived source' if binding is entry else 'exact reviewed MPN'}))
conditional_envelopes.sort(key=lambda q:q['reference'])
minimum=None;pairs=0
for i,(side,name,g,details) in enumerate(known):
 for other_side,other,h,other_details in known[i+1:]:
  if side!=other_side:continue
  pairs+=1;gap=g.distance(h);area=g.intersection(h).area;minimum=gap if minimum is None else min(minimum,gap)
  if area>1e-12 or gap<catalog['minimumSameSideGapMm']-1e-9:fail.append({'parts':[name,other],'side':side,'gapMm':gap,'overlapMm2':area,'envelopes':[details,other_details]})
r={'gateVersion':2,'catalogueRevision':catalog.get('catalogueRevision',1),'nativeSha256':sha,'checkerSha256':digest(Path(__file__).read_bytes()),'sharedContractCheckerSha256':digest(Path(__file__).with_name('native_gate_common.py').read_bytes()),'bodyCatalogSha256':CATALOG_SHA256,'scope':__doc__,'componentCount':sum(q['type']=='pcb_component' for q in rows),'knownBodyCount':len(known),'unknownBodies':unknown,'explicitlyExcluded':excluded,'sameSidePairsChecked':pairs,'minimumBodyGapMm':minimum,'minimumRequiredGapMm':catalog['minimumSameSideGapMm'],'findings':fail,'axisChecks':axis_checks,'axisFailures':axis_failures,'sourceIdentityFailures':source_identity_failures,'conditionalPackageEnvelopeContracts':conditional_envelopes,'packageEnvelopeContractsSha256':PACKAGE_ENVELOPE_CONTRACTS_SHA256,'spatialResultConditionalOnIncomingInspection':bool(conditional_envelopes),'passed':not unknown and not fail and not axis_failures and not source_identity_failures,'heightAndAssemblyProcessQualified':False,'manufacturingApproval':False};a.output.parent.mkdir(parents=True,exist_ok=True);a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2));raise SystemExit(not r['passed'])
