from pathlib import Path
import gzip,json,hashlib,math,collections,struct,ast,csv
P=Path(__file__).parent;R=Path('/workspace/hdmi-baseline');H=R/'handoff/hdmi-55x40';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();native=Path('/workspace/hdmi-ms-connector-paste-v1/candidate.circuit.json.gz');raw=gzip.decompress(native.read_bytes());N=hashlib.sha256(raw).hexdigest();assert N=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6';data=json.loads(raw);old=json.loads(gzip.decompress(Path('/workspace/hdmi-ms-minimal-copper-v1/candidate.circuit.json.gz').read_bytes()));assert len(data)==len(old);changes=[]
for x,y in zip(old,data):
 if x!=y:assert x['type']==y['type']=='pcb_solder_paste' and {k:v for k,v in x.items()if k not in ['width','height']}=={k:v for k,v in y.items()if k not in ['width','height']};changes.append(y.get('pcb_solder_paste_id'))
assert len(changes)==200
source={v['source_component_id']:v for v in data if v['type']=='source_component'};nets={q['subcircuit_connectivity_map_key']:q['name'] for q in data if q['type']=='source_net'};ports=collections.defaultdict(list)
for q in data:
 if q['type']=='source_port':ports[q['source_component_id']].append({'pin':q.get('pin_number'),'name':q['name'],'net':nets.get(q.get('subcircuit_connectivity_map_key'))})
pop=json.load(open('/workspace/hdmi-wholeboard-inventory/population.json'));assert pop['nativeSha256']==N;fitted={q['ref']for q in pop['components']};dcpaths=[Path('/workspace/hdmi-ms-raw035-power/module/dist/rail-drop-3.3v-carrier-'+x+'v.json')for x in ['3.3','1.8']];D=[json.load(open(p))for p in dcpaths];railnames=list(D[0]['rails']);assert len(railnames)==17
nom={'VDD_CORE':1.1,'VDD_MPU':1.1,'VDDS_DDR':1.35,'VDD_1V8':1.8,'PMIC_LDO2':3.3,'VDD_3V3':3.3,'GPIO_IO':3.3,'CM4_3V3':3.3,'CM4_1V8':1.8,'VDDS_RTC':1.8,'VIN_5V':5.,'PMIC_AC':5.,'VSYS':4.75,'HDMI_1V2':1.2,'HDMI_3V3':3.3,'HDMI_AVDD33':3.3,'HDMI_AVDD12':1.2,'GPIO_1V8':1.8,'DDR_VREF':.675}
caprows=[];capby=collections.defaultdict(list)
for c in source.values():
 if c['name']not in fitted or c.get('ftype')!='simple_capacitor':continue
 ps=ports[c['source_component_id']];ns={x['net']for x in ps};v=c.get('capacitance');derived=False
 if v is None and c.get('manufacturer_part_number')=='CL21A226MAQNNNE':v=22e-6;derived=True
 row={'ref':c['name'],'mpn':c.get('manufacturer_part_number'),'nominalFarad':v,'valueDerivedFromExactManufacturer22uPart':derived,'directNets':sorted(str(x)for x in ns),'effectiveCapacitanceGuaranteed':False};caprows.append(row)
 if 'GND'in ns:
  for n in ns-{'GND',None}:
   if n in nom:capby[n].append(row)
static=[]
for n in railnames:
 static.append({'net':n,'nominalV':nom[n],'dcScenarios':[{'id':label,'receiptSha256':sha(path),'nativeSourceSha256':d['circuitSha256'],'source':d['rails'][n]['source'],'currentA':d['rails'][n]['currentA'],'worstCopperDropMv':d['rails'][n].get('worstDcDropMv'),'lowDcV':d['rails'][n].get('lowDcAtConnector',d['rails'][n].get('lowDc')),'highDcV':d['rails'][n].get('highDcAtConnector',d['rails'][n].get('highDc')),'receiptModelFailureList':d['dcFailures']}for label,path,d in zip(['carrier3v3_600mA','carrier1v8_600mA'],dcpaths,D)],'native4fCopperEquivalentTo035':True,'localDirectNetNominalCaps':capby[n],'groundReturnIrDropIncluded':False,'closedLoopTransientEstablished':False})
controls=['PMIC_POWER_EN','GLOBAL_EN','RUN_PG','CM4_EN1V8','PMIC_PGOOD'];refs=['DDR_VREF','PMIC_BYPASS','PMIC_INTLDO','PMIC_BAT','HDMI_CEC_BIAS'];sw=['PMIC_SW1','PMIC_SW2','PMIC_SW3','CM4_SW3','CM4_SW1'];feedback=['CM4_FB3','CM4_FB1'];inventory=[]
for v in data:
 if v['type']!='source_net':continue
 name=v['name'];kind='supply'if name in nom else'ground-return'if name=='GND'else'switching-node'if name in sw else'reference-bias-or-float'if name in refs else'sequencing-control'if name in controls else'feedback'if name in feedback else'signal-or-other';inventory.append({'net':name,'classification':kind,'nativeIsPower':v.get('is_power',False),'dcCovered':name in railnames})
ldo1=D[0]['rails'];I12=ldo1['HDMI_1V2']['currentA'];I33=ldo1['HDMI_3V3']['currentA'];thermal=[]
for ref,vin,vout,I,iq,theta in [('U_HDMI_1V2',3.3,1.2,I12,.001,231.1),('U_HDMI_3V3',5.25,3.234,I33,.001,100.2),('U_GPIO_1V8_unselected',3.3,1.8,0,.00004,100.2)]:
 power=(vin-vout)*I+vin*iq;thermal.append({'ref':ref,'vinV':vin,'voutV':vout,'outputCurrentA':I,'engineeringGroundCurrentAllowanceA':iq,'dissipationW':power,'jedecThetaCPerW':theta,'estimatedJunctionAtAmbient25C':25+theta*power,'estimatedJunctionAtAmbient85C':85+theta*power,'zeroMarginAmbientFor125C':125-theta*power,'mountedThermalPathKnown':False,'notGuaranteedActualPartTemperature':True})
# PMIC and external buck losses are conditional conversion-loss allocations.
pmic=[]
for vsys in [4.5,4.75,5.0]:
 for eta in [.85,.90,.95,1.]:
  LDO=(vsys-1.8)*(ldo1['VDD_1V8']['currentA']+ldo1['VDDS_RTC']['currentA'])+(vsys-3.3)*(ldo1['VDD_3V3']['currentA']+ldo1['PMIC_LDO2']['currentA']+.00004);buckPower=1.35*.6+1.1*(1+.4);loss=LDO+buckPower*(1/eta-1)+vsys*.01;pmic.append({'vsysV':vsys,'conditionalEfficiency':eta,'ldoPassLossW':LDO,'allocatedBuckLossW':buckPower*(1/eta-1),'totalWith10mAReserveW':loss,'thetaCperW':30.4,'zeroMarginAmbient125C':125-30.4*loss,'allConverterLossAllocatedToPmicIsConservativeUnderAssumedEfficiency':True,'excludesAcSwitchLossAndBoardHeatCoupling':True})
external=[]
for n,V,I in [('CM4_3V3',3.3,.6176887544483985),('CM4_1V8',1.8,.60061)]:
 for eta in [.85,.90,.95]:
  loss=V*I*(1/eta-1);external.append({'rail':n,'conditionalEta':eta,'allConversionLossAllocatedToIcW':loss,'thetaCperW':188.2,'zeroMarginAmbient125C':125-188.2*loss,'notGuaranteedEfficiencyOrActualDieLoss':True})
# Required response, not a feedback/IC model. Ignore ESR only to expose optimistic upper time.
latencies=[]
for n,I in [('CM4_3V3',.6),('CM4_1V8',.6),('VDD_MPU',1.),('VDDS_DDR',.6),('VDD_CORE',.4)]:
 low=nom[n]*(.975 if n.startswith('CM4')else .96);margin=nom[n]-low
 for C in [5e-6,10e-6,20e-6]:latencies.append({'rail':n,'stepA':I,'assumedEffectiveFarad':C,'nominalToScreenLowBudgetV':margin,'optimisticZeroEsrMaximumUncorrectedStepDurationSeconds':C*margin/I,'closedLoopResponseGuaranteed':False})
fw=P/'firmware-replay/images/bsp-validation.json';f=json.load(open(fw));assert f['passed']and len(f['checks'])==110
scope={'nativeSha256':N,'revision':'original4f defaultGPIO3.3/265fitted; optional1.8historicalseparate','powerNetInventory':inventory,'railCountDc':17,'rails':static,'decouplingInventory':caprows,'powerMetadataIssue':'LCD_VSYNC is erroneously taggedis_power in native metadata but is a signal; GPIO_IO/PMIC_LDO2/filteredrails omittednativepowerflag. Classification here follows actualfunction, notblindflag. No netchange.','standaloneLdoThermalScreens':thermal,'pmicThermalSensitivity':pmic,'externalBuckThermalSensitivity':external,'loadStepLatencyRequirements':latencies,'existingActualSourceHashPreserved':True,'firmwareActualEntryPassed':True,'firmwareChecks':110,'firmwareActualReportSha256':sha(fw),'physicalEvidence':False,'wholePowerPass':False,'excluded':['Contact resistance/current sharing/returncurrent distribution','GND bounce and commonimpedancecoupling not solved by17positive-rail runs','Regulatorclosedloopmacromodels/PFM/UVLOcurrentlimit dynamics','Mountedthermalpaths/capbiasageESR/ESL/saturationhotDCR','PMICAC/USBhandover/batteryfloatingstartup guarantee','MS7210dedicatedpin51limits/packageclamps incomplete','ROMpreSPLclock and actualboot/calibration not measured']};(P/'power-report.json').write_text(json.dumps(scope,indent=2)+'\n')
coverage=[]
for n in railnames:coverage.append({'id':'power-'+n,'label':n,'kind':'static-power','status':'partial','scope':'Exact4f-copper-equivalent035 DC stress both separate600mArail cases; source/ground/thermal/transient assumptions open.','source':'power-report.json','sourceSha256':sha(P/'power-report.json'),'linkCount':0,'caseCount':2,'directions':[],'rates':[],'corners':['GPIO3.3','85C-copper','carrier3v3_600mA','carrier1v8_600mA'],'worstCaseId':None,'caseIds':['carrier3v3_600mA','carrier1v8_600mA'],'limits':{'physicalGuarantee':False,'contactBudgetClosed':False}})
coverage+=[{'id':'firmware-MS108','label':'MS108 actual compiled/image checks','kind':'firmware','status':'complete','scope':'Actual unchangedverify.py executed110checks; hardwareboot/calibrationnotclaimed.','source':'firmware-replay/images/bsp-validation.json','sourceSha256':sha(fw),'linkCount':0,'caseCount':110,'directions':[],'rates':[],'corners':['CPU600MHz','DDR400MHz','RGB565720p60','MMC25MHz3.3V'],'worstCaseId':None,'caseIds':[],'limits':{'hardwareBootTested':False}}, {'id':'ground-return-power','label':'Ground return and contact coupling','kind':'unmodeled','status':'not-modeled','scope':'Positive-railDCsolves do not establishGNDIRdrop/bounce/contactsharing. Connectivityis separate.','source':'power-report.json','sourceSha256':sha(P/'power-report.json'),'linkCount':0,'caseCount':0,'directions':[],'rates':[],'corners':[],'worstCaseId':None,'caseIds':[],'limits':{'qualification':False}}];(P/'public-bridge.json').write_text(json.dumps({'nativeSha256':N,'coverage':coverage,'cases':[],'channelBarsNotApplicable':True},indent=2)+'\n');print(json.dumps({'rails':len(static),'coverage':len(coverage),'capacitors':len(caprows),'sourceNets':len(inventory),'firmware110Pass':True}))
