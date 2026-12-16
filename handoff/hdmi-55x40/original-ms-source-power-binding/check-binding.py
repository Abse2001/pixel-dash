#!/usr/bin/env python3
import hashlib,json,re,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
B=Path('/workspace/hdmi-release-build/output/build/uboot-2025.01')
D=Path('/workspace/hdmi-ms-raw035-power/module')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
f=B/'board/abse/am3354_cm4/board.c';s=f.read_text();assert '(ddr_setting & 0x3f) != 0x12' in s
elf=B/'spl/u-boot-spl';tool=Path('/workspace/hdmi-release-build/output/host/bin/arm-linux-objdump')
dis=subprocess.check_output([str(tool),'-d','--disassemble=scale_vcores',str(elf)],text=True)
assert re.search(r'movs\s+r0, #14',dis) and re.search(r'and.w\s+r3, r3, #63',dis) and re.search(r'cmp\s+r3, #18',dis)
(HERE/'actual-scale-vcores.txt').write_text(dis)
mlo=Path('/workspace/hdmi-release-build/output/images/MLO');assert mlo.read_bytes().find((B/'spl/u-boot-spl.bin').read_bytes())==520
inputs={str(p):sha(p) for p in [f,elf,tool,mlo,B/'spl/u-boot-spl.bin',Path('/workspace/hdmi-retained-primary/pmic-current.pdf'),D/'check-rail-drop.py']}
cases=[]
for carrier in ['3.3','1.8']:
 p=D/('dist/rail-drop-3.3v-carrier-'+carrier+'v.json');r=json.loads(p.read_text());rr=r['rails'];i=lambda k:rr[k]['currentA']
 # Current-conserving source ledger, no copper solve or asserted efficiency guarantee.
 pouts=1.35*i('VDDS_DDR')+1.1*i('VDD_MPU')+1.1*i('VDD_CORE')
 ldo=i('VDD_1V8')+i('VDD_3V3')+i('PMIC_LDO2')+i('VDDS_RTC')
 other=i('VIN_5V')-1.25
 allowance=1.8-other
 sensitivities=[]
 for vsys in [4.5,4.65,4.75]:
  for eta in [.80,.85,.90]:
   # IQ input reserve explicitly additional; not claimed guaranteed max.
   iq=.01;ipmic=ldo+pouts/(vsys*eta)+iq
   sensitivities.append(dict(vsysV=vsys,buckEfficiencyConditional=eta,inputQuiescentReserveA=iq,pmicInputA=ipmic,totalVinA=other+ipmic,necessaryAggregate1_8APass=other+ipmic<=1.8))
 cases.append(dict(carrierStressRail=carrier,existingReceiptSha256=sha(p),nativeSha256=r['circuitSha256'],buckOutputPowerNominalW=pouts,ldoPassCurrentA=ldo,otherVinBranchesExistingStressA=other,maximumPmicInputForAggregate1_8A=allowance,oldIndependentPmicInputA=1.25,oldIndependentVsysSinkA=i('VSYS'),oldVsysSinksAreNotCoupled= True,minimumCommonEfficiencyAt4_65Vand10mAReserve=pouts/(4.65*(allowance-ldo-.01)),sensitivities=sensitivities))
# Preserve per-output600mA contract: simultaneous case is additional, not waived.
r0=json.loads((D/'dist/rail-drop-3.3v-carrier-3.3v.json').read_text())['rails']
i3=r0['CM4_3V3']['currentA'];i18=.60061
noncarrier=r0['VIN_5V']['currentA']-1.25-r0['CM4_3V3']['currentA']*3.3/(4.75*.85)-r0['CM4_1V8']['currentA']*1.8/(4.75*.85)
p_carrier=i3*3.3+i18*1.8
sim=[]
for vin in [4.75,5.0,5.25]:
 for vsys_drop in [0.,.15,.25]:
  for eta in [1.,.90,.85]:
   # eta=1/zero-drop is an unattainable ideal lower bound, not selected implementation.
   pmic=ldo+pouts/((vin-vsys_drop)*eta)+(.0 if eta==1 else .01)
   total=pmic+p_carrier/(vin*eta)+noncarrier
   sim.append(dict(vinV=vin,vsysDropV=vsys_drop,commonBuckEfficiency=eta,idealLowerBoundOnly=eta==1,pmicInputA=pmic,totalVinA=total,aggregate1_8APass=total<=1.8))
simultaneous=dict(externalEachRailA=.6,cm4_3v3IncludingInternalA=i3,cm4_1v8IncludingInternalA=i18,carrierOutputPowerW=p_carrier,otherVinDirectCurrentA=noncarrier,assumption='Both output contracts exercised together. Original fixed PMIC output stress retained. No invented workload scaling. One common efficiency sensitivity used for five bucks; no guaranteed efficiency asserted.',cases=sim)
report=dict(sourceInputsSha256=inputs,actualMloContainsSplBinAtOffset=520,simultaneous600mAEach=simultaneous,ddrVoltageNominalV=1.35,ddrRegisterAddress=14,ddrCode=18,primary='TPS65217 SLVSB64I device comparison Table5: DCDC1 D variant1.35V; DEFDCDC1 Table16:010010=1.35V',compiledCheckVerified=True,earlier1_5VSummaryIsIncorrect=True,firmwareNativeImageChanged=False,existingDcDdrModelVoltageCorrectionNeeded=False,cases=cases,coupledPowerScope='Diagnostic current-conserving source ledger, not a fresh copper solve, vendor efficiency guarantee, per-contact sharing qualification or manufacturing pass. Output currents remain original stress loads; no CPU-MHz scaling. All nominal voltage power arithmetic excludes load-dependent converter/path losses beyond declared efficiency and IQ reserve. Actual VSYS lower bound must be established with a coupled solve before any operating rating.',oldReceiptsPreserved=True)
(HERE/'binding-and-coupled-budget.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({k:report[k]for k in ['ddrVoltageNominalV','compiledCheckVerified','existingDcDdrModelVoltageCorrectionNeeded']}));print([(c['carrierStressRail'],c['minimumCommonEfficiencyAt4_65Vand10mAReserve'])for c in cases])
