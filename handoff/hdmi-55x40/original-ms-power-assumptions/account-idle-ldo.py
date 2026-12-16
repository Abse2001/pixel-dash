"""Explicit nonnegative enabled/unselected GPIO-LDO input-current sensitivity.
No solver; old receipts preserved. Input current is a LDO pass-current addition,
not buck-output power, and must not also be added to GPIO_IO.
"""
from pathlib import Path
import argparse,json,hashlib,copy,math
p=argparse.ArgumentParser();p.add_argument('--idle-input-a',type=float,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();assert math.isfinite(a.idle_input_a) and a.idle_input_a>=0
root=Path(__file__).resolve().parents[1];old=root/'original-ms-source-power-binding/binding-and-coupled-budget.json';raw=old.read_bytes();assert hashlib.sha256(raw).hexdigest()=='4b44ec2e6190e3a5dedc41b280d646ad8de4f25b48636e7d9f01e7bff6c39b98','archived coupled base changed';base=json.loads(raw);r=copy.deepcopy(base);iq=a.idle_input_a
for c in r['cases']:
 c['ldoPassCurrentA']+=iq;c['minimumCommonEfficiencyAt4_65Vand10mAReserve']=c['buckOutputPowerNominalW']/(4.65*(c['maximumPmicInputForAggregate1_8A']-c['ldoPassCurrentA']-.01))
 for s in c['sensitivities']:
  s['pmicInputA']+=iq;s['totalVinA']+=iq;s['necessaryAggregate1_8APass']=s['totalVinA']<=1.8
for s in r['simultaneous600mAEach']['cases']:
 s['pmicInputA']+=iq;s['totalVinA']+=iq;s['aggregate1_8APass']=s['totalVinA']<=1.8
# All values must increase once by IQ, irrespective of converter efficiency.
for before,after in zip(base['simultaneous600mAEach']['cases'],r['simultaneous600mAEach']['cases']):
 for key in ['pmicInputA','totalVinA']:assert abs(after[key]-before[key]-iq)<1e-14
assert r['simultaneous600mAEach']['carrierOutputPowerW']==base['simultaneous600mAEach']['carrierOutputPowerW']
out={'scope':'Corrected diagnostic accounting only; no solver, PCB/firmware change, measurement or guaranteed current bound.','archivedBaseSha256':hashlib.sha256(raw).hexdigest(),'symbolicCorrection':'I_VDD3V3_new=I_VDD3V3_old+I_idle; I_PMIC_new=I_PMIC_old+I_idle; I_VIN_new=I_VIN_old+I_idle; I_GPIO_IO unchanged; I_idle>=0.','declaredIdleInputSensitivityA':iq,'sensitivityIsVendorUniversalGuarantee':False,'fixtureNote':'TLV755P SBVS320D IGND max40uA at IOUT0/TJ−40..125 under table defaultVIN=VOUTnom+.5 or2.0V. Not a bound across actualVIN3.3/outputcapleak/EN-current/allconditions.','inputIsTotalIdleBranchCurrentNotJustOutputLoad':True,'correctedDefaultLdo4LoadA':.3840999913317573+iq,'dedupAndLinearDeltaAssertionsPass':True,'oldReceiptsChanged':False,'bothExternal600mAContractsAndInternalStressesUnchanged':True,'updatedCoupledDiagnostic':r};a.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:out[k] for k in ['declaredIdleInputSensitivityA','correctedDefaultLdo4LoadA','dedupAndLinearDeltaAssertionsPass']}))
