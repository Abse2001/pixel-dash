import json,hashlib,gzip,collections,math
from pathlib import Path
p=Path('/workspace/hdmi-ms-inductor-review');raw=gzip.decompress(Path('/workspace/hdmi-ms-connector-paste-v1/candidate.circuit.json.gz').read_bytes());rows=json.loads(raw);sources={q['source_component_id']:q for q in rows if q['type']=='source_component'};st={q['source_trace_id']:q for q in rows if q['type']=='source_trace'};nets=collections.defaultdict(set)
for q in rows:
 if q['type']in['pcb_trace','pcb_via']and q.get('net_name'):
  k=q.get('subcircuit_connectivity_map_key')or st.get(q.get('source_trace_id'),{}).get('subcircuit_connectivity_map_key')
  if k:nets[k].add(q['net_name'])
receipts={};loads={}
for case in ['3.3','1.8']:
 f=Path('/workspace/hdmi-ms-raw035-power/module/dist/rail-drop-3.3v-carrier-'+case+'v.json');r=json.load(f.open());receipts[case]={'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'nativeSha256':r['circuitSha256'],'scope':'Existing035modelstress—not physicalcurrent nor fresh4fdynamicpass;4fpaste-onlychange leaves these electricalinputs unchanged.'};loads[case]={k:v['currentA']for k,v in r['rails'].items()}
def pins(s):return[{'pin':q['pin_number'],'nets':sorted(nets[q.get('subcircuit_connectivity_map_key')])}for q in rows if q['type']=='source_port'and q['source_component_id']==s['source_component_id']]
ind=[{**s,'pinBindings':pins(s)}for s in sources.values()if s.get('manufacturer_part_number')=='LQM2HPN2R2MG0L'];assert len(ind)==5 and all(s['inductance']=='2.2uH'for s in ind)
caps={}
for rail in ['VSYS','VDDS_DDR','VDD_MPU','VDD_CORE','VIN_5V','CM4_3V3','CM4_1V8']:
 cs=[]
 for s in sources.values():
  if not s['name'].startswith('C_'):continue
  ns=[v['nets']for v in pins(s)]
  if any(rail in n for n in ns)and any('GND'in n for n in ns):
   cv=s.get('capacitance');der=False
   if s['name']=='C_CARRIER_HOLD':assert s['manufacturer_part_number']=='CL21A226MAQNNNE';cv=22e-6;der=True
   assert isinstance(cv,(int,float));cs.append({'ref':s['name'],'mpn':s['manufacturer_part_number'],'nominalFarad':cv,'nominalFromExactMpnBecauseSourceFieldAbsent':der})
 caps[rail]={'directSameNetCaps':cs,'nominalSumFarad':sum(v['nominalFarad']for v in cs),'localityESLAndMountedEffectiveCapacitanceQualified':False}
calc=[]
for ref,rail,vout,fMHz,fscope in [('L_PMIC1','VDDS_DDR',1.35,1.95,'PublishedPMICminimum; electricaltabledefaultVBAT3.6V±5%/TJ27Cunlessnoted—notinventedfullPVTguarantee'),('L_PMIC2','VDD_MPU',1.1,1.95,'samePMICfixture'),('L_PMIC3','VDD_CORE',1.1,1.95,'samePMICfixture'),('L_CM4_3V3','CM4_3V3',3.3,1.5,'TLVtypicalonly; atVOUT2.5/TJ25Ctable—notguaranteedfmin'),('L_CM4_1V8','CM4_1V8',1.8,1.5,'TLVtypicalonly; atVOUT2.5/TJ25Ctable—notguaranteedfmin')]:
 for hz,label in [(fMHz*1e6,'stated-frequency-screen')]+([(1e6,'explicit1MHzsensitivity-not-guarantee')]if ref.startswith('L_CM4')else[]):
  imax=max(loads[c][rail]for c in loads);L=(1.5e-6 if ref.startswith('L_PMIC')else 2.2e-6*.7);Vin=5.5;di=vout*(1-vout/Vin)/(L*hz);pk=imax+di/2;rms=math.sqrt(imax**2+di**2/12);calc.append({'ref':ref,'rail':rail,'voltageNominalV':vout,'case':label,'loadCurrentA':imax,'loadSource':'Maxoftwoexplicitcarrier-loadstresscases; notsimultaneous600mA/railnorCPUMHzmeasuredcurrent','VinEngineeringUpperV':Vin,'effectiveLConditionalMinH':L,'Lscope':'TI-TLVanticipated−30%LCmatrixsensitivity; notMurataLvsI/Tguarantee. PMICpublishedLmin1.5uH separately recorded.','frequencyHz':hz,'frequencyScope':fscope,'ripplePpA':di,'peakStaticA':pk,'rmsCcmA':rms,'outputCapRippleRmsA':di/math.sqrt(12),'TLVrequiredIsatAt20percentMarginA':pk*1.2 if ref.startswith('L_CM4')else None,'TLVrequiredIsatAt30percentMarginA':pk*1.3 if ref.startswith('L_CM4')else None,'belowPrintedItemp1_3A85C':rms<=1.3,'belowPrintedItemp0_97A125C':rms<=.97,'DCR0_1OhmReferenceLossW':rms*rms*.1,'guaranteedSaturationPass':False,'CCMformulaNotPFMOrStartupOrTransientBound':True})
out={'nativeSha256':hashlib.sha256(raw).hexdigest(),'inductors':ind,'capacitorInventory':caps,'existingDcLoadReceiptBindings':receipts,'calculations':calc,'MurataItempNotIsat':True,'wholePowerOrPhysicalPass':False,'nativeSoftwareKitChanged':False};(p/'five-inductor-application.json').write_text(json.dumps(out,indent=2)+'\n');print([(q['ref'],q['case'],round(q['peakStaticA'],4),round(q['rmsCcmA'],4))for q in calc])
