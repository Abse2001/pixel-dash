#!/usr/bin/env python3
"""Separate low-clock isolation candidate. Never changes original MS7210 or direct-input checkpoint."""
import copy,hashlib,json,pathlib,xml.etree.ElementTree as E
p=pathlib.Path(__file__).resolve().parent;r=json.loads((p/'adv7513-schematic.json').read_bytes());r=copy.deepcopy(r);r['kind']='isolated-vga-electrical-candidate-not-routed';cs=r['components'];tx=next(c for c in cs if c['ref']=='U_HDMI_ADV');signals=[f'SYSBOOT{i}' for i in range(16)]+['LCD_DE','LCD_HSYNC','LCD_VSYNC','LCD_PCLK_UPSTREAM'];out={n:'ISO_'+n for n in signals}
for pin,n in list(tx['pins'].items()):
 if n in out:tx['pins'][pin]=out[n]
clk=next(c for c in cs if c['ref']=='R_ADV_PCLK');clk['pins']['1']=out['LCD_PCLK_UPSTREAM']
# 83-ball GRG/ZRG/NMU pin assignments from TI SCES552E table5-1. G3 has NO ball.
rows=['A','B','C','D','E','F','G','H','J','K','L','M','N','P'];balls={f'{row}{col}':'GND' for row in rows for col in range(1,7) if (row,col)!=('G',3)}
for bank,(lo,hi) in enumerate([('B','C'),('D','E'),('F','G'),('H','J'),('K','L'),('M','N')],1):
 for ch,(row,col) in enumerate([(lo,6),(lo,5),(hi,6),(hi,5)],1):
  i=4*(bank-1)+ch-1;n=signals[i] if i<len(signals) else 'GND';balls[f'{row}{col}']=n;balls[f'{row}{7-col}']=out[n] if i<len(signals) else f'NC_AVC_B{bank}_{ch}'
 balls[f'A{7-bank}']='ADV_VIDEO_OE_N' if bank<6 else 'GPIO_IO';balls[f'P{7-bank}']='GPIO_IO'
for row in ['B','D','H','L','N']:balls[row+'3']='ADV_DVDD_1V8';balls[row+'4']='GPIO_IO'
assert len(balls)==83
cs.append(dict(ref='U_VIDEO_ISO',value='SN74AVC24T245NMUR',footprint='nFBGA83_10x4.5mm_VENDOR_LAND_REVIEW_REQUIRED',pins=balls))
def add(ref,value,pins):cs.append(dict(ref=ref,value=value,pins=pins))
add('R_VIDEO_OE','10kohm',{'1':'GPIO_IO','2':'ADV_VIDEO_OE_N'})
for i,n in enumerate(signals):add(f'R_ISO_OFF_{i}','47kohm',{'1':out[n],'2':'GND'})
for i,row in enumerate(['B','D','H','L','N']):
 add(f'C_ISO_A{i}','100nF',{'1':'GPIO_IO','2':'GND'});add(f'C_ISO_B{i}','100nF',{'1':'ADV_DVDD_1V8','2':'GND'})
r['mode']=dict(name='640x480p60_VGA_feature_change',pixelclockHz=25175000,hactive=640,hfrontPorch=16,hsync=96,hbackPorch=48,vactive=480,vfrontPorch=10,vsync=2,vbackPorch=33,hsyncActive=0,vsyncActive=0);r['oeControl']=dict(net='ADV_VIDEO_OE_N',reuseOldSocNet='HDMI_RST_N_GPIO1_27',removeOldResetPulldown=True,default='pulled high disabled',enable='drive low only after receiver rails operational; no assumption PD output pin controls this gate');r['routed']=False
b=(json.dumps(r,indent=2)+'\n').encode();(p/'adv7513-isolated-vga.json').write_bytes(b)
e=E.Element('export',version='E');ec=E.SubElement(e,'components')
for c in cs:
 ce=E.SubElement(ec,'comp',ref=c['ref']);E.SubElement(ce,'value').text=c['value']
 if c.get('footprint'):E.SubElement(ce,'footprint').text=c['footprint']
nn=E.SubElement(e,'nets')
for code,n in enumerate(sorted({n for c in cs for n in c['pins'].values() if not n.startswith('NC_')}),1):
 ne=E.SubElement(nn,'net',code=str(code),name=n)
 for c in cs:
  for pin,net in c['pins'].items():
   if net==n:E.SubElement(ne,'node',ref=c['ref'],pin=pin)
E.indent(e);E.ElementTree(e).write(p/'adv7513-isolated-vga.net',encoding='utf-8',xml_declaration=True)
checks=[]
for freq in [25175000,27000000,74250000]:
 # OPP50 bounds used at lower clocks, avoiding unproven OPP100 assertion.
 period=1e9/freq;tco,invalid=(3.,3.) if freq<=1e9/15.8 else (1.9,1.7);half=.45*period;relative=4.4-.5
 su=half-tco-1.8-relative;hold=half-invalid-1.3-relative
 checks.append(dict(clockHz=freq,oppBounds='OPP50' if tco==3 else 'OPP100_required',relativeTranslatorDelayBudgetNs=relative,remainingSetupNs=su,remainingHoldNs=hold,prePcbTimingArithmeticPassed=su>0 and hold>0))
assert checks[0]['prePcbTimingArithmeticPassed'] and not checks[2]['prePcbTimingArithmeticPassed']
receipt=dict(schematicSha256=hashlib.sha256(b).hexdigest(),mode=r['mode'],components=len(cs),translatorBallCount=len(balls),powerOffIoffMaxUA=5,pullDownOhm=47000,leakageOnlyPowerOffVoltageBoundV=5e-6*47000,activeHighStaticMarginV=1.71-.2-1.35,activeLowStaticMarginV=.7-.2,timing=checks,clockAndDataUseOnePackage=True,guaranteedPackageSkewAssumed=False,fullNativeBoardPassed=False,powerRampBrownoutAndMountedElectricalPassed=False)
(p/'isolated-vga-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
