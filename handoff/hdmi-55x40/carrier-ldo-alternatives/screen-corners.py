#!/usr/bin/env python3
"""Source-derived scalar regulator/path corner screen; no native or hardware acceptance."""
import json,pathlib,hashlib,argparse
p=argparse.ArgumentParser();p.add_argument('output',type=pathlib.Path);a=p.parse_args()
carrier_low=3.3*.975;carrier_high=3.3*1.025
external=.2;postlimiter_internal=.016;switch_max=.135;one_contact_max=.09;pcb_allocation=.002
# Internal buffers are behind the switch, but do not traverse the carrier contact.
loss=(external+postlimiter_internal)*switch_max+external*one_contact_max+pcb_allocation
parts=[]
for name,imin,imax,offset in [('LT3045',98e-6,102e-6,.002),('LT3041',99e-6,101e-6,.002)]:
 ideal_min=(carrier_low+loss+offset)/imin;ideal_max=(carrier_high-offset)/imax
 # A resistor design allocation pending actual exact MPN/tolerance/TCR/life review.
 deviation=.0015;nominal_min=ideal_min/(1-deviation);nominal_max=ideal_max/(1+deviation)
 candidates=[]
 for r in [33200.,33300.,33243.2]:
  lo=imin*r*(1-deviation)-offset-loss;hi=imax*r*(1+deviation)+offset
  candidates.append(dict(nominalResistanceOhm=r,loadedCarrierLowV=lo,noLoadCarrierHighV=hi,lowMarginV=lo-carrier_low,highMarginV=carrier_high-hi,passesScalarScreen=lo>=carrier_low and hi<=carrier_high,exactResistorPartQualified=False))
 parts.append(dict(regulator=name,currentReferenceBoundsA=[imin,imax],fullRangeOffsetBoundV=offset,idealZeroToleranceResistorRangeOhm=[ideal_min,ideal_max],idealResistorIntervalNonempty=ideal_min<=ideal_max,resistorDeviationAllocation=deviation,nominalResistorRangeWithAllocationOhm=[nominal_min,nominal_max],allocatedIntervalNonempty=nominal_min<=nominal_max,candidates=candidates))
assert not parts[0]['idealResistorIntervalNonempty'] and parts[1]['allocatedIntervalNonempty']
report=dict(scriptSha256=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),scope=__doc__,carrierLimitsV=[carrier_low,carrier_high],externalLoadA=external,postLimiterInternalLoadA=postlimiter_internal,switchLoadA=external+postlimiter_internal,maxSwitchResistanceOhm=switch_max,maxSingleContactResistanceOhm=one_contact_max,pcbVoltageDropAllocationV=pcb_allocation,loadedPathDropV=loss,pathDropIfInternalLoadWereOmittedV=external*switch_max+external*one_contact_max+pcb_allocation,omittedInternalLoadErrorV=postlimiter_internal*switch_max,parts=parts,limitations=['Resistor deviation is an explicit design allocation, not a new vendor guarantee','PCB loss is an allocation pending actual common-native DC solve','Reference full-range rows include line/load/temperature; separate typical regulation rows are not added as guarantees','LT3041 DC corners require load strictly above1mA; dedicated upstream bleeder remains to select','No ripple/transient, contact heating, current-limit dynamics, reverse leakage at all temperatures, Ceff/stability, startup/thermal or complete BOM/package/native qualification'],manufacturingApproval=False,commonNativePassed=False)
a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'loadedPathDropV':loss,'LT3045Feasible':parts[0]['idealResistorIntervalNonempty'],'LT3041ConditionalFeasible':parts[1]['allocatedIntervalNonempty'],'LT3041NominalRangeOhm':parts[1]['nominalResistorRangeWithAllocationOhm']}))
