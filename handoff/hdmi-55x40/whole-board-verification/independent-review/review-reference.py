from pathlib import Path
import json,hashlib,math
P=Path(__file__).parent;I=Path('/workspace/hdmi-wholeboard-inventory');S=Path('/workspace/hdmi-wholeboard-si');H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();r=json.load(open(I/'reference-bias.json'));pop=json.load(open(I/'population.json'));parts={q['ref']:q for q in pop['components']};inv=json.load(open(S/'net-endpoints.json'))['nets'];byref={}
for n,ps in inv.items():
 for q in ps:byref.setdefault(q['ref'],set()).add(n)
assert r['sourceSha256']==H(I/'reference-bias.py')and r['populationSha256']==H(I/'population.json');assert r['nativeSha256']==pop['nativeSha256']
assert parts['R_VREF_TOP']['native']['resistance']==parts['R_VREF_BOT']['native']['resistance']==1000
assert byref['R_VREF_TOP']=={'VDDS_DDR','DDR_VREF'}and byref['R_VREF_BOT']=={'GND','DDR_VREF'}
assert len(r['knownCapRefs'])==4
for ref in r['knownCapRefs']:assert parts[ref]['fitted']and byref[ref]=={'DDR_VREF','GND'}
C=sum(parts[q]['native']['capacitance']for q in r['knownCapRefs']);assert math.isclose(C,400e-9,rel_tol=1e-14)
rows=r['referenceCases'];assert len(rows)==len(set(x['id']for x in rows))==9 and r['analyticalCaseCount']==9
assert {x['supplyV']for x in rows}=={1.283,1.35,1.45};err=[]
for x in rows:
 # Independent nodal conductance/current balance, instead of divider ratio expression.
 G=1/x['topOhm']+1/x['bottomOhm'];rhs=x['supplyV']/x['topOhm']-x['assumedTotalLeakageA'];v=rhs/G;err.append(abs(v-x['referenceV']));assert abs(v-x['referenceV'])<1e-15
 assert abs((v-x['supplyV']/2)*1000-x['deviationFromHalfSupplymV'])<1e-10
 assert abs(math.log(100)*C/G*1e6-x['lumpedTimeToOnePercentUs'])<1e-9
 assert x['nominalCapPf']==C*1e12
assert not r['physicalQualified'];cal=r['calibrationResistors'];assert parts['R_VTP']['native']['resistance']==cal['R_VTPohm']==49.9;assert parts['R_ZQ']['native']['resistance']==cal['R_ZQohm']==240;assert math.isclose(cal['nominalClockDqsOhm'],43.912)
out={'scope':'Independent nodal DC/KCL and lumped scalar settling replay only; no new board solve or reset/calibration measurement.','actualFitted1k1kVerified':True,'actualFourCaps400nFVerified':True,'uniqueCases':9,'maximumKclReplayDifferenceV':max(err),'worstDeviationFromHalfActualSupplymV':max(abs(x['deviationFromHalfSupplymV'])for x in rows),'nominal1PercentSettlingMicroseconds':math.log(100)*500*C*1e6,'calibrationNominalR49p9And240Verified':True,'assumptions':['±1%resistors; total±3uAdeclaredleak notmanufacturerpinmaximum','1.283/1.35/1.45V sensitivitypoints notsimultaneouslyguaranteed corners','400nFnominal notmountedCeff/ESR/ESL; no reset-relative startup guarantee','No VREF tolerance/compliance or hardwarecalibration pass asserted'],'physicalQualified':False,'sourceSha256':{str(f):H(f)for f in [I/'reference-bias.py',I/'reference-bias.json',I/'population.json',S/'net-endpoints.json']}}
(P/'reference-bias-peer.json').write_text(json.dumps(out,indent=2)+'\n');print(H(P/'reference-bias-peer.json'),out['worstDeviationFromHalfActualSupplymV'])
