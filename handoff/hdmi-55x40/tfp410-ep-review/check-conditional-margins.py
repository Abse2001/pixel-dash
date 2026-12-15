#!/usr/bin/env python3
"""Reproduce conditional bounds; this is not electrical or manufacturing qualification."""
import argparse,hashlib,json
from pathlib import Path

def dc(source_min,receiver_min,receiver_max,signal_loss=0,ground_error=0):
 if not 3.135<=source_min<=3.465 or not 3<=receiver_min<=receiver_max<=3.6:
  raise ValueError('Outside reviewed 3.3-V supply operating envelope')
 if min(signal_loss,ground_error)<0:raise ValueError('Negative error allocation')
 return {'highMarginV':source_min-.45-signal_loss-ground_error-.7*receiver_max,
         'lowMarginV':.3*receiver_min-.45-signal_loss-ground_error}

def timing(mhz,skew=0,jitter=0):
 if not 25<=mhz<=165:raise ValueError('Outside receiver clock range')
 if min(skew,jitter)<0:raise ValueError('Negative timing uncertainty')
 # Opposite-edge launch/capture only; OPP50 worst launch window +/-3ns.
 # Use receiver's 165MHz tabulated1.5ns as a conditional target, not a new25MHz guarantee.
 return .45*1000/mhz-3-1.5-skew-jitter

def run():
 here=Path(__file__).resolve().parent
 c=(here/'source-contract.json').read_bytes()
 tests=[]
 def ok(name,passed):tests.append({'name':name,'passed':bool(passed)})
 ok('Shared3.3V steady-state ideal tracking margin',abs(dc(3.3,3.3,3.3)['highMarginV']-.54)<1e-12)
 ok('Opposite supply corners remain explicit',abs(dc(3.135,3,3.6)['highMarginV']-.165)<1e-12)
 ok('170mV loss rejects that corner',dc(3.135,3,3.6,.17)['highMarginV']<0)
 ok('Fixed2.4V floor cannot cover3.6Vreceiver',2.4-.7*3.6<0)
 for name,call in [('Out-of-range clock rejected',lambda:timing(24)),('Out-of-range source rejected',lambda:dc(2.9,3,3.3))]:
  try:call();ok(name,False)
  except ValueError:ok(name,True)
 ok('Timing uncertainty can exhaust budget',timing(25.175,14)<0)
 out={'sourceContractSha256':hashlib.sha256(c).hexdigest(),'checkerSha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
      'examples':{'commonRail3V3ZeroOtherError':dc(3.3,3.3,3.3),'source3V135receiver3V6ZeroOtherError':dc(3.135,3,3.6),'oppositeCorners170mVLoss':dc(3.135,3,3.6,.17)},
      'conditionalOppositeEdgeTimingBudgetNsBeforeSkewJitter':timing(25.175),
      'nominalClockLowerRangeHeadroomFraction':1-25/25.175,'tests':tests,
      'allTestsPassed':all(t['passed'] for t in tests),'actualSharedRailContractProvided':False,
      'receiver25MHzSetupHoldGuaranteedByThisCalculation':False,'fullElectricalQualification':False,'manufacturingApproval':False}
 return out
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);a=p.parse_args();r=run();a.output.write_text(json.dumps(r,indent=2)+'\n');raise SystemExit(0 if r['allTestsPassed'] else 1)
