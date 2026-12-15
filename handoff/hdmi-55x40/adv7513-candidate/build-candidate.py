#!/usr/bin/env python3
"""Produce a new electrical schematic candidate, never mutate original routed artwork."""
import hashlib,json,pathlib,xml.etree.ElementTree as E
p=pathlib.Path(__file__).resolve().parent
pins={1:'ADV_DVDD_1V8',11:'ADV_DVDD_1V8',31:'ADV_DVDD_1V8',51:'ADV_DVDD_1V8',12:'ADV_PLL_1V8',13:'ADV_PLL_1V8',15:'ADV_AVDD_1V8',19:'ADV_AVDD_1V8',25:'ADV_AVDD_1V8',29:'ADV_3V3',65:'GND',2:'LCD_VSYNC',63:'LCD_DE',64:'LCD_HSYNC',53:'LCD_PCLK_DIRECT',16:'HDMI0_HOTPLUG',17:'HDMI0_CLK_N',18:'HDMI0_CLK_P',20:'HDMI0_TX0_N',21:'HDMI0_TX0_P',23:'HDMI0_TX1_N',24:'HDMI0_TX1_P',26:'HDMI0_TX2_N',27:'HDMI0_TX2_P',22:'GND',14:'ADV_REXT',33:'HDMI0_SCL',34:'HDMI0_SDA',35:'HDMI_I2C_SCL',36:'HDMI_I2C_SDA',28:'NC_ADV_INT'}
for i in [3,4,5,6,7,8,9,10,30,32]:pins[i]='GND'
data_pins={d:(62-d if d<9 else 52 if d==9 else 60-d) for d in range(24)}
# RGB565 carried on 16 separate wires; expand into parallel RGB888 using grounded low bits.
logical={**{d:f'SYSBOOT{d-8}' for d in range(19,24)},**{d:f'SYSBOOT{d-5}' for d in range(10,16)},**{d:f'SYSBOOT{d-3}' for d in range(3,8)}}
for d,pin in data_pins.items():pins[pin]=logical.get(d,'GND')
assert set(pins)==set(range(1,66))
components=[dict(ref='U_HDMI_ADV',value='ADV7513BSWZ',footprint='LQFP-64_EP_10x10mm_P0.5mm_VENDOR_LAND_REVIEW_REQUIRED',pins={str(k):v for k,v in sorted(pins.items())})]
def add(ref,value,connections):components.append(dict(ref=ref,value=value,pins=connections))
add('R_ADV_REXT','887ohm1%',{'1':'ADV_REXT','2':'GND'})
add('R_ADV_PCLK','33ohm_initial_source_termination',{'1':'LCD_PCLK_UPSTREAM','2':'LCD_PCLK_DIRECT'})
# Independent designated 1.8V regulator: never share GPIO_IO or inherit the MS7210 1.2V supply.
add('U_ADV_1V8','TPS7A2618DRVR',{'1':'ADV_1V8_RAW','2':'GND','3':'GND','4':'VDD_3V3','5':'GND','6':'VDD_3V3','7':'GND'})
for ref,rail in [('L_ADV_D','ADV_DVDD_1V8'),('L_ADV_A','ADV_AVDD_1V8'),('L_ADV_P','ADV_PLL_1V8')]:add(ref,'10uH_filter_ADI_reference_review_DCR_saturation',{'1':'ADV_1V8_RAW','2':rail})
add('L_ADV_3','10uH_filter_ADI_reference_review_DCR_saturation',{'1':'VDD_3V3','2':'ADV_3V3'})
for ref,rail in [('C_ADV_IN','VDD_3V3'),('C_ADV_OUT','ADV_1V8_RAW'),('C_ADV_D','ADV_DVDD_1V8'),('C_ADV_A','ADV_AVDD_1V8'),('C_ADV_P','ADV_PLL_1V8'),('C_ADV_3','ADV_3V3')]:add(ref,'10uF_effective_capacitance_review',{'1':rail,'2':'GND'})
for pin in [1,11,31,51,12,13,15,19,25,29]:add(f'C_ADV_PIN{pin}','100nF',{'1':pins[pin],'2':'GND'})
for ref,net in [('R_ADV_SDA','HDMI_I2C_SDA'),('R_ADV_SCL','HDMI_I2C_SCL')]:add(ref,'2kohm',{'1':'GPIO_IO','2':net})
for ref,net in [('R_ADV_DDCSDA','HDMI0_SDA'),('R_ADV_DDCSCL','HDMI0_SCL')]:add(ref,'1.8kohm',{'1':'HDMI_5V_DDC','2':net})
add('R_ADV_HPD','10kohm',{'1':'HDMI0_HOTPLUG','2':'GND'})
design=dict(kind='electrical-schematic-candidate-not-routed-board',baseCommit='2bb35dec5b6ddaae77169583e9e45b41fc5646dc',preservedNativeSha256='957df71c175f9c67d2dd97b512df4e80b8bfc953c6a9f40359ce383131d4fbd8',components=components,ports=dict(rgb565=[f'SYSBOOT{i}' for i in range(16)],clock='LCD_PCLK_UPSTREAM',sync=['LCD_DE','LCD_HSYNC','LCD_VSYNC']),removeFromMs7210Assembly=['U_HDMI','HDMI1V2_regulator_and_bypass','MS7210_REXT_value','PCLK_split_divider_and_clamps','old_MS7210_init_service','CEC_route_to_transmitter'],gpioIoAssemblyVoltage=3.3,populateIndependent=True,routed=False,manufacturingHold=True)
b=(json.dumps(design,indent=2)+'\n').encode();(p/'adv7513-schematic.json').write_bytes(b)
# KiCad XML netlist interchange with actual physical pin numbers. This is a schematic netlist, no placement claim.
e=E.Element('export',version='E');cs=E.SubElement(e,'components')
for c in components:
 ce=E.SubElement(cs,'comp',ref=c['ref']);E.SubElement(ce,'value').text=c['value']
 if 'footprint' in c:E.SubElement(ce,'footprint').text=c['footprint']
nets=E.SubElement(e,'nets');allnets=sorted({v for c in components for v in c['pins'].values() if not v.startswith('NC_')})
for code,net in enumerate(allnets,1):
 ne=E.SubElement(nets,'net',code=str(code),name=net)
 for c in components:
  for pin,n in c['pins'].items():
   if n==net:E.SubElement(ne,'node',ref=c['ref'],pin=pin)
E.indent(e);E.ElementTree(e).write(p/'adv7513-schematic.net',encoding='utf-8',xml_declaration=True)
# Datasheet timing arithmetic only, remaining PCB/jitter budget, no physical pass.
timing=[]
for freq in [74250000,148500000]:
 T=1e9/freq
 timing.append(dict(clockHz=freq,periodNs=T,opp100CycleLimitPassed=T>=7.9,opp50CycleLimitPassed=T>=15.8,setupBudgetNs=.45*T-1.9-1.8,holdBudgetNs=.45*T-1.7-1.3))
receipt=dict(schematicSha256=hashlib.sha256(b).hexdigest(),nativeBoardCandidateProduced=False,components=len(components),transmitterPhysicalPins=65,videoWires=16,clockArchitecture='Single data rate RGB565 expanded into RGB888, opposite-edge sampling',timing=timing,physicalTestsPerformed=False,manufacturingHold=True)
(p/'build-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
