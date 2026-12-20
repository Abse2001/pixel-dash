from pathlib import Path
import json,hashlib,math,ast,collections,re
P=Path(__file__).parent;I=Path('/workspace/hdmi-wholeboard-inventory');S=Path('/workspace/hdmi-wholeboard-si');sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();r=json.load(open(I/'control-results.json'));pop=json.load(open(I/'population.json'));inv=json.load(open(S/'net-endpoints.json'));parts={x['ref']:x for x in pop['components']};nets=inv['nets'];byref=collections.defaultdict(set)
for n,ps in nets.items():
 for x in ps:byref[x['ref']].add(n)
assert len(nets)==206 and pop['populationCount']==265
assert pop['nativeSha256']==inv['nativeSha256']==r['nativeSha256']
assert r['populationSha256']==sha(I/'population.json')and r['inventorySha256']==sha(S/'net-endpoints.json')
assert r['sourceFilesSha256']['control-checks.py']==sha(I/'control-checks.py')
assert r['sourceFacts']['sourcePdfSha256']==sha(I/'primary/UM10204.pdf')
k=math.log(7/3);assert abs(k-r['sourceFacts']['riseFactor'])<1e-15
assert len(r['i2cNodes'])==13 and len(r['rcCases'])==39 and len(r['bootstrapCases'])==48
for c in r['rcCases']:
 assert parts[c['ref']]['fitted'];assert c['net']in byref[c['ref']]
 assert abs(c['rise30to70ns']-k*c['Rohm']*c['totalAssumedBusCapPf']*1e-3)<1e-9
noderes={x['ref']:x for x in r['i2cNodes']}
for ref,node in noderes.items():
 assert parts[ref]['native']['resistance']==node['nominalPullupOhm'];assert {node['net'],node['supplyNet']}==byref[ref]
 assert node['actualEndpoints']==nets[node['net']]
word=0
for row in r['bootstrapRows']:
 ref=row['pullRef'];assert ref=='R_SYSBOOT'+str(row['bit'])and parts[ref]['fitted']
 assert row['supplyNet']in byref[ref];isHigh='GPIO_IO'in byref[ref];assert isHigh==(row['bias']=='high');word|=int(isHigh)<<row['bit']
 assert parts[ref]['native']['resistance']==row['pullOhm']
 assert abs(row['lumpedRboundOhm']-row['pullOhm']-sum(parts[x]['native']['resistance']for x in row['seriesResistors']))<1e-9
 for cap in row['knownCapRefs']:assert parts[cap]['fitted'] and 'GND'in byref[cap]
for c in r['bootstrapCases']:
 row=r['bootstrapRows'][c['bit']];assert abs(c['timeTo70PercentBiasNs']-(-math.log(.3))*c['lumpedRboundOhm']*c['knownPlusAssumedCapPf']*.001)<1e-8
 assert abs(c['leakageDisplacementBoundmV']-c['assumedLeakageMicroamp']*1e-3*c['lumpedRboundOhm'])<1e-9
assert word==0x4017 and r['bootstrapWordHex']=='0x4017';assert not r['physicalPass'] and not r['freshChannelSolves']
# Static adapter/plan audit only: no numerical channel execution or output mutations.
e=json.load(open(S/'expanded-case-index.json'));assert len(e['cases'])==e['count']==504;assert len(set(c['id']for c in e['cases']))==504;assert len(e['rejectedInitialNominalCaseIds'])==27
bad=[]
for j in e['cases']:
 for n,src,dst in zip(j['nets'],j['src'],j['dst']):assert src in {p['ref']for p in nets[n]}
 if j['group']in ['DDR3L-clock','DDR3L-address-control']:assert j['io']['rt']is None
 if j['group'].startswith('DDR3L'):assert j['io']['v']==1.35
 if j['group']=='DDR3L-DQS'and'-write-typ'in j['id']and j['io']['ron']!=43.912:bad.append({'id':j['id'],'ron':j['io']['ron'],'compiledNominalExpectedRon':43.912})
assert all(x['group']not in ['DDR3L-clock','DDR3L-address-control']or x['io']['rt']is None for x in e['cases'])
files=[I/'control-checks.py',I/'control-results.json',I/'population.json',I/'primary/UM10204.pdf',S/'net-endpoints.json',S/'plan-cases.py',S/'expand-plans.py',S/'expanded-case-index.json',S/'channel-runner-v2.py',S/'configure.py',S/'calibrate.py',S/'calibration.json',S/'adapted/fdsolve.py']
out={'scope':'Independent source/plan review and scalar arithmetic replay; NO numerical board-channel execution. Active batch outputs never written.','nativeSha256':r['nativeSha256'],'controlCaseCounts':{'pullups':13,'rcCases':39,'strapBits':16,'strapCases':48,'totalAnalyticCases':87},'controlScalarArithmeticReplayed':True,'fittedPopulationAnd206EndpointBindingVerified':True,'physicalStrapWord':'0x4017','nxpFormulaLimitsMatch':True,'i2cScope':'100kHz actual DTS control bus;400kHz comparison only. RC rise criteria do not establish sink/VIL/capacitance/powered-off/I2Cprotocol or boot success. ±1%R,20/100/400pF,±5uAstrap leakage are declared assumptions.','expandedPlannedCaseCount':504,'rejectedInitialPhantomRttCases':27,'addressAndClockNoPhantomRttVerified':True,'ddr1v35Verified':True,'findingDqsNominalDrive':bad,'differentialAmplitudeFinding':'channel-runner-v2 applies +io.v and -io.v: differential incremental step2*io.v. DDR2.7V/USB1.6V are not literal physical differential swings. Make per-leg incremental normalization explicit or use voltage halves ifio.vmeansdifferentialswing. No change to actual board implied.','completionCaveats':['run-expanded marks process exit0 complete and prior results present as prior-complete; admission should also validate finite arrays/metrics and case/native/source hashes, and exclude all27rejected initial cases.','Stepper is linear finite increment model with ideal railACground and generic drivers. Simulation completion is not electrical/protocol pass.','DQS120/60ohm staticODT scenarios and high/lowdriver sensitivities do not modelODT switching/training or guarantee PVT.'],'calibrationScope':'Saved25/100/200ohm resistor responses only validate normalization; not nativegeometry/electromagnetic/channel calibration. Source reviewed, not rerun by thispeer.','sourceSha256':{str(f):sha(f)for f in files},'physicalPass':False}
(P/'review.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({'scalar87Replay':True,'planned504':True,'rejected27':True,'dqsNominalFindings':len(bad),'receiptSha256':sha(P/'review.json')}))
