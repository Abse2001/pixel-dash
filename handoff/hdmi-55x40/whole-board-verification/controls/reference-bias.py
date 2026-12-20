"""Actual fitted DDR reference divider and calibration-resistor sensitivities.
No vendor pin-leakage guarantee, complete power sequencing, or calibration result.
"""
from pathlib import Path
import json,math,hashlib
P=Path(__file__).resolve().parent;pop=json.loads((P/'population.json').read_text());parts={c['ref']:c for c in pop['components']};inv=json.loads(Path('/workspace/hdmi-wholeboard-si/net-endpoints.json').read_text())['nets'];R=lambda n:float(parts[n]['native']['resistance']);C=lambda n:float(parts[n]['native']['capacitance']);caps=[q['ref'] for q in inv['DDR_VREF'] if q['ref'].startswith('C_') and parts[q['ref']]['fitted']]
assert R('R_VREF_TOP')==R('R_VREF_BOT')==1000
assert all(parts[n]['fitted'] for n in ['R_VREF_TOP','R_VREF_BOT','R_VTP','R_ZQ'])
totalC=sum(C(n) for n in caps);cases=[]
for supply in [1.283,1.35,1.45]:
 for label,rtf,rbf,leak in [('ratio-low',1.01,.99,3e-6),('nominal',1.,1.,0.),('ratio-high',.99,1.01,-3e-6)]:
  rt=R('R_VREF_TOP')*rtf;rb=R('R_VREF_BOT')*rbf;th=rt*rb/(rt+rb);v=supply*rb/(rt+rb)-leak*th
  cases.append({'id':'vref-'+str(supply)+'-'+label,'supplyV':supply,'case':label,'topOhm':rt,'bottomOhm':rb,'assumedTotalLeakageA':leak,'referenceV':v,'fractionOfActualSupply':v/supply,'deviationFromHalfSupplymV':(v-supply/2)*1000,'nominalCapPf':totalC*1e12,'lumpedTimeToOnePercentUs':math.log(100)*th*totalC*1e6})
assert max(abs(c['deviationFromHalfSupplymV']) for c in cases)<9
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
r={'nativeSha256':pop['nativeSha256'],'populationSha256':H(P/'population.json'),'sourceSha256':H(Path(__file__)),'scope':'Fitted passive DDR reference-divider DC and lumped settling sensitivity. Whole-board step/startup, pin leakage and Vref receiver tolerance are not qualified.','netNames':['DDR_VREF','DDR_VTP','DDR_ZQ'],'knownCapRefs':caps,'knownCapFarad':totalC,'referenceCases':cases,'calibrationResistors':{'R_VTPohm':R('R_VTP'),'R_ZQohm':R('R_ZQ'),'nominalAddrDataFactor':1,'nominalClockDqsFactor':.88,'nominalAddrDataOhm':R('R_VTP'),'nominalClockDqsOhm':R('R_VTP')*.88,'nominalDramRzqDiv6Ohm':R('R_ZQ')/6,'scope':'Nominal compiled-contract factor models, not hardware VTP/ZQ/PVT calibration proof.'},'assumptions':['Three supply points1.283/1.35/1.45V are sensitivities; no simultaneous supply/leak/cap guarantee.','Dividerresistors±1%, nominalshuntC, total±3uA declaredleakagefixture (notmanufacturer-establishedpinbound).','All listedcapacitors assumed linear at nominalvalue; DCbias/temp/tolerance notincluded insettling.','Lumped timeassumesinstant upstreamsource; actualreset/DDRinitializationrelative torailramp remainsunmeasured.'],'physicalQualified':False,'analyticalCaseCount':len(cases)}
(P/'reference-bias.json').write_text(json.dumps(r,indent=2,allow_nan=False)+'\n');sha=H(P/'reference-bias.json')
g={'id':'ddr-reference-bias','label':'DDR VREF, VTP and ZQ bias','kind':'static-control','status':'partial','scope':'Nine fitted-divider supply/leakage sensitivities; nominal400nF and1k/1k divider, calibration resistors checked. Not a calibrated physical receiver guarantee.','source':'downloads/reference-bias.json','sourceSha256':sha,'linkCount':3,'caseCount':len(cases),'caseIds':[],'netNames':r['netNames'],'directions':[],'rates':[],'corners':['ratio-low','nominal','ratio-high'],'limits':r['assumptions']}
(P/'reference-bridge.json').write_text(json.dumps({'nativeSha256':pop['nativeSha256'],'coverage':[g],'cases':[]},indent=2)+'\n');print(json.dumps({'cases':len(cases),'worstDeviationFromHalfSupplymV':max(abs(c['deviationFromHalfSupplymV']) for c in cases),'nominalCapNf':totalC*1e9,'resultSha256':sha}))
