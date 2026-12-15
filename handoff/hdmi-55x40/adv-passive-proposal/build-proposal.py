#!/usr/bin/env python3
"""Reproduce a reviewed source-only passive proposal; never writes native geometry or approves procurement."""
import argparse,collections,copy,csv,hashlib,importlib.util,json,math,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def validate(catalog,intent):
 parts={c['ref']:c for c in intent['components']};selected=catalog['selections'];refs={s['ref'] for s in selected};excluded={'U_HDMI_ADV','U_VIDEO_ISO','U_ADV_1V8','C_ADV_1V8_IN','C_ADV_1V8_OUT','R_ADV_FB_UP','R_ADV_FB_DN'}
 if len(parts)!=63 or len(selected)!=56 or len(refs)!=56 or refs!=set(parts)-excluded:raise ValueError('Exact reviewed56 passive cohort required')
 spec=importlib.util.spec_from_file_location('nominal',HERE.parent/'adv7513-candidate/nominal_values.py');module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
 for s in selected:
  value=module.nominal(parts[s['ref']]['value'],s['unit'])
  if value!=s['nominalSI']:raise ValueError('Nominal mismatch: '+s['ref'])
  package=catalog['packages'][s['packageId']]
  if package['pinCount']!=2:raise ValueError('Two-terminal passive required')
  if s['kind']=='resistor':
   code=re.fullmatch(r'TNPW0402([0-9RKM]{4})BEED',s['mpn'])
   if not code:raise ValueError('Reviewed Pb-free e3 resistor ordering required')
   match=re.fullmatch(r'([0-9]*)([RKM])([0-9]*)',code[1])
   if not match:raise ValueError('Explicit resistor code required')
   decoded=float((match[1] or '0')+'.'+(match[3] or '0'))*{'R':1,'K':1000,'M':1e6}[match[2]]
   if not 10<=decoded<=100000:raise ValueError('Published TNPW0402 resistance range exceeded')
   if decoded!=value:raise ValueError('Resistor MPN/value mismatch')
  elif s['kind']=='capacitor':
   allowed={'CL05B104KO5NNNC':(1e-7,16),'CL10K106MP8NRWC':(1e-5,10)}
   if allowed.get(s['mpn'])!=(value,s['ratedVoltageV']):raise ValueError('Reviewed capacitor MPN/value/voltage required')
   if s['effectiveCapacitanceQualified'] or s['guaranteedHotBiasedCeffF'] is not None:raise ValueError('No guaranteed hot Ceff established')
  elif s['kind']=='power-inductor':
   if s['mpn']!='XGL5030-103MEC' or value!=1e-5 or s['unit']!='H':raise ValueError('Reviewed10uH power inductor required; ferrite not equivalent')
   if s['LCNoiseTransientAndMechanicalQualified']:raise ValueError('Conditional filter qualification still open')
  else:raise ValueError('Unsupported passive kind')
 return parts,module
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('output',type=Path);a=p.parse_args();contract=json.loads((HERE/'reviewed-inputs.json').read_bytes());catalog_raw=(HERE/'passive-catalog.proposed.json').read_bytes();source_raw=(HERE/'manufacturer-source-review.json').read_bytes();intent_path=HERE.parent/'component-consistency/inputs/current-adv63-intent.json';intent_raw=intent_path.read_bytes()
 if {k:sha(v) for k,v in [('catalogSha256',catalog_raw),('sourceReviewSha256',source_raw),('intentSha256',intent_raw)]}!=contract:raise ValueError('Reviewed input digest mismatch')
 catalog=json.loads(catalog_raw);intent=json.loads(intent_raw);parts,module=validate(catalog,intent);proposed=copy.deepcopy(intent);selected={s['ref']:s for s in catalog['selections']}
 for c in proposed['components']:
  if c['ref'] in selected:c['reviewedPartProposal']=selected[c['ref']]
 assert all(c['pins']==parts[c['ref']]['pins'] and c['value']==parts[c['ref']]['value'] for c in proposed['components'])
 proposed.update(kind='SOURCE_ONLY_PASSIVE_PROPOSAL_NOT_NATIVE_ADOPTION',currentNativeAdopted=False,completeOrderableBomQualified=False,manufacturingApproval=False)
 a.output.mkdir(parents=True,exist_ok=False);(a.output/'electrical-contract.proposed.json').write_text(json.dumps(proposed,indent=2)+'\n')
 with (a.output/'bom-proposal.csv').open('w',newline='') as f:
  writer=csv.writer(f,lineterminator='\n');writer.writerow(['Designator','Manufacturer','Exact MPN proposal','Nominal SI','Unit','Package contract','Qualification'])
  for s in catalog['selections']:writer.writerow([s['ref'],s['manufacturer'],s['mpn'],s['nominalSI'],s['unit'],s['packageId'],'CONDITIONAL_FILTER' if s['kind']=='power-inductor' else 'SOURCE_REVIEWED_NOT_FACTORY_APPROVED'])
 # Four separate branch-concentration hypotheses; not4 simultaneous230mA loads or guaranteed hot DCR.
 dcr25=.0484;alpha=.00393;current=.230;raw_low=1.742;required=1.71;copper=.004;temp_rows=[]
 for temperature in [25,125,165]:
  hot=dcr25*(1+alpha*(temperature-25));low=raw_low-copper-current*hot;temp_rows.append({'componentTemperatureHypothesisC':temperature,'modelDcrOhm':hot,'modelDropV':current*hot,'domainLowHypothesisV':low,'headroomTo1V71HypothesisV':low-required})
 screen={'scope':'Conditional copper-temperature DCR estimate only. Neither raw-LDO corner nor hot DCR is guaranteed; no actual board operating envelope or qualification.','branchCurrentHypothesisA':current,'notSimultaneousFourBranchLoad':True,'rawLdoMinimumHypothesisV':raw_low,'rawMinimumGuaranteed':False,'copperDropReservedV':copper,'requiredDeviceMinimumV':required,'requiredMaximumHotDcrOhm':(raw_low-required-copper)/current,'copperTemperatureCoefficientPerC':alpha,'rows':temp_rows,'nominalLCResonanceHz':1/(2*math.pi*math.sqrt(1e-5*1e-5)),'guaranteedCeffF':None,'lcDampingStartupNoiseQualified':False,'mechanicalQualified':False,'manufacturingApproval':False};(a.output/'filter-conditional-screen.json').write_text(json.dumps(screen,indent=2)+'\n')
 receipt={'producerSha256':sha(Path(__file__).read_bytes()),'inputsSha256':contract,'exactSelectedPassiveCount':56,'kindCounts':dict(collections.Counter(s['kind'] for s in selected.values())),'nominalValuesAndAll63PinBindingsUnchanged':True,'nativeWrites':False,'factorySourcingAcceptance':False,'completeOrderableBomQualified':False,'manufacturingApproval':False,'outputSha256':{f.name:sha(f.read_bytes()) for f in sorted(a.output.iterdir())}};(a.output/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
if __name__=='__main__':main()
