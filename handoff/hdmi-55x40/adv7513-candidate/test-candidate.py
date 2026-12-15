import json,pathlib,xml.etree.ElementTree as E
p=pathlib.Path(__file__).resolve().parent;r=json.loads((p/'adv7513-schematic.json').read_bytes());c={x['ref']:x for x in r['components']};pins=c['U_HDMI_ADV']['pins'];assert len(pins)==65
# Critical independent physical-pin checks against ADI Rev B pin table.
assert {k:pins[k] for k in ['17','18','20','21','23','24','26','27','53','65']}=={'17':'HDMI0_CLK_N','18':'HDMI0_CLK_P','20':'HDMI0_TX0_N','21':'HDMI0_TX0_P','23':'HDMI0_TX1_N','24':'HDMI0_TX1_P','26':'HDMI0_TX2_N','27':'HDMI0_TX2_P','53':'LCD_PCLK_DIRECT','65':'GND'}
assert pins['37']=='SYSBOOT15' and pins['41']=='SYSBOOT11' and pins['45']=='SYSBOOT10' and pins['50']=='SYSBOOT5' and pins['55']=='SYSBOOT4' and pins['59']=='SYSBOOT0'
assert sorted(n for n in pins.values() if n.startswith('SYSBOOT'))==sorted(f'SYSBOOT{i}' for i in range(16))
assert c['U_ADV_1V8']['pins']=={'1':'ADV_1V8_RAW','2':'GND','3':'GND','4':'VDD_3V3','5':'GND','6':'VDD_3V3','7':'GND'}
assert 'HDMI_1V2' not in pins.values() and 'GPIO_IO' not in pins.values()
netlist=E.parse(p/'adv7513-schematic.net');nodes=[x for x in netlist.findall('.//node') if x.get('ref')=='U_HDMI_ADV'];assert len(nodes)==64 and len(set(x.get('pin') for x in nodes))==64 # INT deliberately NC.
t=json.loads((p/'build-receipt.json').read_bytes())['timing'];assert t[0]['opp100CycleLimitPassed'] and not t[0]['opp50CycleLimitPassed'] and not t[1]['opp100CycleLimitPassed'];assert t[0]['setupBudgetNs']>2.3
print('PASS physical pin/power domains, RGB565 wires, XML netlist, and OPP/clock negative controls')
