import json,pathlib,xml.etree.ElementTree as E
p=pathlib.Path(__file__).resolve().parent;r=json.loads((p/'adv7513-isolated-vga.json').read_bytes());c={x['ref']:x for x in r['components']};t=c['U_VIDEO_ISO']['pins'];tx=c['U_HDMI_ADV']['pins']
assert len(t)==83 and 'G3' not in t
# Physical ball independent checks from TI table5-1, including clock and control.
assert t['B6']=='SYSBOOT0' and t['B1']=='ISO_SYSBOOT0' and t['K6']=='LCD_DE' and t['K1']=='ISO_LCD_DE' and t['L5']=='LCD_PCLK_UPSTREAM' and t['L2']=='ISO_LCD_PCLK_UPSTREAM'
assert all(t[row+'3']=='ADV_DVDD_1V8' and t[row+'4']=='GPIO_IO' for row in ['B','D','H','L','N'])
assert all(t['P'+str(i)]=='GPIO_IO' for i in range(1,7)) and t['A1']=='GPIO_IO'
assert all(t['A'+str(i)]=='ADV_VIDEO_OE_N' for i in range(2,7))
assert not any(n.startswith('SYSBOOT') for n in tx.values())
assert tx['37']=='ISO_SYSBOOT15' and tx['59']=='ISO_SYSBOOT0'
assert c['R_ADV_PCLK']['pins']['1']=='ISO_LCD_PCLK_UPSTREAM'
assert len([x for x in c if x.startswith('R_ISO_OFF_')])==20
v=json.loads((p/'isolated-vga-receipt.json').read_bytes());assert v['timing'][0]['prePcbTimingArithmeticPassed'] and not v['timing'][2]['prePcbTimingArithmeticPassed'];assert v['leakageOnlyPowerOffVoltageBoundV']<.3
assert r['mode']['pixelclockHz']==25175000 and r['mode']['hactive']==640
xml=E.parse(p/'adv7513-isolated-vga.net');assert len([n for n in xml.findall('.//node') if n.get('ref')=='U_VIDEO_ISO'])==79 # four unused B outputs NC.
print('PASS 83-ball isolation pinout,20signal connectivity,supply tracking,poweroff leakage bound,explicit VGA vs720p timing controls')
