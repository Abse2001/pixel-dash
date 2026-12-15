#!/usr/bin/env python3
"""Explicit external-port to MS7210 die-VSS conversion. No invented receiver model."""
import argparse, copy, csv, hashlib, json, math
from pathlib import Path

FIELDS=('timeS','pad51MinusPad52V','pad52MinusEp65V','pad51MinusDieInputV','dieVssMinusEp65V')
def validate(contract):
 if contract.get('trueManufacturerGroundPins')!=[65]: raise ValueError('Die ground must use manufacturer E-PAD65 only')
 if 52 in contract.get('dieGroundBondPins',[]): raise ValueError('D8 is not a die-ground bond')
 if contract.get('dieGroundBondPins')!=[65]: raise ValueError('Unqualified package return topology')
 if contract.get('externalPassiveReferencePin')!=52: raise ValueError('Unsupported source-port reference')
 if contract.get('receiverCapAndClampsReturnTo')!='DIE_VSS_VIA_EP65': raise ValueError('Input model return must be die VSS via EP65')
 if contract.get('requiresPad52ToEp65Transfer') is not True: raise ValueError('External D8/EP transfer may not be silently zeroed')
 if contract.get('requiresSignalAndEpPackageDrops') is not True: raise ValueError('Package voltage drops required')
def transform(row):
 v={key:float(row[key]) for key in FIELDS}
 if not all(math.isfinite(x)for x in v.values()): raise ValueError('Missing or nonfinite voltage/time')
 return dict(timeS=v['timeS'],pad51MinusEp65V=v['pad51MinusPad52V']+v['pad52MinusEp65V'],
             dieInputMinusDieVssV=v['pad51MinusPad52V']+v['pad52MinusEp65V']-v['pad51MinusDieInputV']-v['dieVssMinusEp65V'])
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('contract',type=Path);p.add_argument('--self-test',type=Path);p.add_argument('--csv',type=Path);p.add_argument('--output',type=Path);a=p.parse_args()
 c=json.loads(a.contract.read_text());validate(c)
 if a.self_test:
  sample=dict(zip(FIELDS,[1e-9,.8,.07,.02,.03]));v=transform(sample);assert abs(v['pad51MinusEp65V']-.87)<1e-12 and abs(v['dieInputMinusDieVssV']-.82)<1e-12
  bads=[]
  for name,change in [('D8 promoted to die ground',dict(dieGroundBondPins=[52,65])),('D8 to EP transfer omitted',dict(requiresPad52ToEp65Transfer=False)),('Capacitor tied to D8 return',dict(receiverCapAndClampsReturnTo='PAD52'))]:
   q=copy.deepcopy(c);q.update(change)
   try:validate(q)
   except ValueError:bads.append(dict(control=name,rejected=True))
   else:raise ValueError('Negative topology accepted')
  try:transform({k:v for k,v in sample.items()if k!='pad52MinusEp65V'})
  except KeyError:bads.append(dict(control='Missing physical board reference-transfer waveform',rejected=True))
  else:raise ValueError('Missing channel accepted')
  r=dict(scope='Synthetic topology/reference algebra only; not a waveform or field/receiver pass',contractSha256=hashlib.sha256(a.contract.read_bytes()).hexdigest(),sample=sample,converted=v,
         naivePad51Minus52WouldDifferFromDieVssByV=.02,negativeControls=bads,
         conditionalErrorBound='abs(Vdie_input_minus_Vdie_VSS - Vpad51_minus_Vpad52) <= Bboard52_EP + Bsignal_package + BdieVSS_EP',
         conditionalTimingErrorBound='Only if a positive minimum crossing slope is established: delta_t <= summed_voltage_error_bound / minimum_slope. No supplied production package/board bound is invented.',
         syntheticSensitivityOnly={'summedVoltageErrorV':.05,'minimumCrossingSlopeVPerS':.5e9,'timingBoundS':1e-10},
         numericalBoundsGuaranteedByManufacturer=False,actualClockPass=False,manufacturingApproval=False)
  a.self_test.write_text(json.dumps(r,indent=2)+'\n');print('PASS synthetic EP-reference identity and four negative controls; no physical pass')
 if a.csv:
  if not a.output:raise ValueError('--output required')
  with a.csv.open()as f:rows=list(csv.DictReader(f))
  converted=[transform(row)for row in rows]
  if not converted:raise ValueError('Empty waveform')
  if any(b['timeS']<=a['timeS']for a,b in zip(converted,converted[1:])):raise ValueError('Time must increase')
  with a.output.open('w')as f:
   w=csv.DictWriter(f,fieldnames=list(converted[0]));w.writeheader();w.writerows(converted)
if __name__=='__main__':main()
