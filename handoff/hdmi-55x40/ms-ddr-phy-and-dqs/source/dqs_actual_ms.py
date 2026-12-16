"""Separately named periodic DQS matched-template analog screen; no launch-phase/setup-hold claim."""
import os,json,hashlib,itertools
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert H(HERE/'ddr_si3.py')=='da98d729e865eba63b7d137c24b7fdaf2f91dcef81e764c2799ecbf61c4e7772'
assert H(HERE/'../ddr/ddr-cpu-ram.routed.json')=='1feea06015cd320fe32955e70a5880e8a7c3ee425aae9f98678f7fb4932821b9'
assert os.environ.get('DDR_STACKUP')=='JLC06101H-3313'
import ddr_si3 as m
contract={'nativeSha256':'4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6','scope':'Each actualDQSleg segmentedroute is a separately labeled geometrically-matched two-channel template. It is NOT a jointly reconstructed unequal-leg physical pair.','legs':['DDR_DQS0','DDR_DQSn0','DDR_DQS1','DDR_DQSn1'],'writeRonOhm':[43.21204272,43.912,44.61722672],'readRonOhm':40.0,'writeCdiePf':[2.3,3.7],'readCpuCdiePf':2.5,'writeStaticRttOhm':[120.0,60.0],'readRtt':'off (actualPHY_CTRL1localODTbits00)','sourceRampsPs':{'write':200,'read':150},'periodicBits':80,'evaluatedHalfPeriods':[20,78],'halfPeriodPs':1250,'differentialThresholdV':.32,'thresholdScope':'Write: MicronTable24p48 2*AC160; read: explicitengineeringcomparison, notTIguaranteedACdifflevel. Also check modeledsingleendedVREF±.16.','overshootUnderLimitV':.4,'overshootScope':'Same instantaneousengineeringbound asstock, notfullvendorACovershootareaqualification','sourceAndReceiverPackageScope':'Stockfixedsource1pF/receiver0.5pF+1.5nH/Cdiepartition unchanged; CPUreadload2.5pF assumed. Does not claimwholeDRAMcap describesCPUreceiver.','notModeled':['DQ/DQScorrelatedlaunchphase','burstpreamble/postamble/gating','ODTswitching/turnaround','jointasymmetricpairgeometry','PVTdriverIVandcalibratedSlowwaveforms','externalaggressors']}
print('DQS_CASE_CONTRACT '+json.dumps(contract,sort_keys=True),flush=True);clk=[k%2 for k in range(80)];rows=[]
for leg in contract['legs']:
 cells,vias,per=m.cells_of_cached(leg)
 for mode in('write','read'):
  rons=contract['writeRonOhm']if mode=='write'else[40.0];caps=[2.3e-12,3.7e-12]if mode=='write'else[2.5e-12];odts=[120.0,60.0]if mode=='write'else[None]
  cases=[dict(outer='3313',inner='JLC06101H-3313',Rs=rs,Cdie=cd,Rtt=rtt,pat=None)for rs,cd,rtt in itertools.product(rons,caps,odts)]
  cl=cells if mode=='write'else cells[::-1];vl=vias if mode=='write'else[len(cells)-k for k in vias]
  out,bits,steps=m.simulate(cases,cl,vl,2,lambda case,line:clk if line==0 else[1-x for x in clk],80,1.25e-9,200e-12 if mode=='write'else 150e-12)
  delay=int(round(m.flight(leg,'3313','JLC06101H-3313')/m.DT));print('TEMPLATE '+leg+' '+mode+' '+json.dumps(dict(routeMm=per,vias=len(vias),flightSteps=delay,cases=len(cases))),flush=True)
  for j,c in enumerate(cases):
   va=out[:,j,0];vb=out[:,j,1];diff=va-vb;ov=float(max(va[20*steps:].max(),vb[20*steps:].max())-m.VDD);un=float(-min(va[20*steps:].min(),vb[20*steps:].min()));first=0;settled=0;complete=True;recross=False
   for bi in range(20,78):
    left=bi*steps+delay;right=(bi+1)*steps+delay;a=va[left:right];b=vb[left:right];d=diff[left:right]
    valid=((d>=.32)&(a>=m.VREF+.16)&(b<=m.VREF-.16))if clk[bi]else((d<=-.32)&(b>=m.VREF+.16)&(a<=m.VREF-.16))
    if not valid.any()or not valid[-1]:complete=False;break
    f=int(np.argmax(valid));lastbad=np.flatnonzero(~valid);z=int(lastbad[-1]+1)if len(lastbad)else 0;first=max(first,f);settled=max(settled,z);recross=recross or bool((~valid[f:]).any())
   passed=complete and ov<=.4 and un<=.4
   row={'mode':mode,'templateLeg':leg,'case':c,'passed':bool(passed),'validThroughFinalHalfperiodSamples':complete,'maxFirstThresholdPs':first*m.DT*1e12,'maxSettledThresholdPs':settled*m.DT*1e12,'minimumSettledTailPs':(steps-settled)*m.DT*1e12 if complete else None,'thresholdRecrossingObserved':recross,'overV':ov,'underV':un,'routeMm':per,'vias':len(vias)};rows.append(row);print('DQS_ROW '+json.dumps(row,default=float,sort_keys=True),flush=True)
assert len(rows)==52
print('DQS_CASE_RESULTS '+json.dumps({'allRequestedPeriodicCasesPass':all(q['passed']for q in rows),'caseCount':len(rows),'cases':rows,'pairedSetupHoldQualified':False,'hardwareTested':False,'sourcePhaseBound':False},default=float,sort_keys=True),flush=True)
