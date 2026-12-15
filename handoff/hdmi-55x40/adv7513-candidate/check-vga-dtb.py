#!/usr/bin/env python3
import argparse,ast,hashlib,json,pathlib,struct
p=argparse.ArgumentParser();p.add_argument('dtb',type=pathlib.Path);a=p.parse_args();here=pathlib.Path(__file__).resolve().parent;root=here.parents[2]
tree=ast.parse((root/'software/am3354-cm4/verify.py').read_text());m=ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ['dtb','compat']],type_ignores=[]);scope=dict(struct=struct,need=lambda ok,msg:None);exec(compile(m,'existing_fdt_parser','exec'),scope);nodes=scope['dtb'](a.dtb);lcd=scope['compat'](nodes,'ti,am33xx-tilcdc');adv=scope['compat'](nodes,'adi,adv7513');assert len(lcd)==len(adv)==1 and lcd[0][1]['max-pixelclock']==struct.pack('>I',25175)
assert not scope['compat'](nodes,'panel-dpi')
assert not any('gpio-hog' in q for q in nodes.values()),'No GPIO hog may enable video early'
pad=[];labels=[]
for name,q in nodes.items():
 if 'pinctrl-single,pins' in q:
  b=q['pinctrl-single,pins'];v=struct.unpack('>'+str(len(b)//4)+'I',b);assert len(v)%3==0;pad += [(name,x,conf|mux) for x,conf,mux in zip(v[::3],v[1::3],v[2::3]) if x==0x6c]
 if b'ADV_VIDEO_OE_N\0' in q.get('gpio-line-names',b''):labels.append(q['gpio-line-names'].split(b'\0').index(b'ADV_VIDEO_OE_N'))
assert len(pad)==1 and pad[0][2]==0x37,('GPMC_A11 must be mode7 INPUT pullUP, no output-pulldown',pad)
assert labels==[27],labels
assert b'HDMI_RST_N' not in a.dtb.read_bytes()
print(json.dumps(dict(compiledDtbSha256=hashlib.sha256(a.dtb.read_bytes()).hexdigest(),maxPixelclockKHz=25175,advBridgePresent=True,oldPanelAbsent=True,oeGpioLine=27,oePinmuxHex='0x37',oeInputPullup=True,noGpioHog=True,fullBspRebuilt=False,hardwareBooted=False),indent=2))
