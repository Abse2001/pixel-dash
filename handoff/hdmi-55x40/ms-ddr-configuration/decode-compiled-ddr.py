#!/usr/bin/env python3
"""Bind actual ARM SPL constants to source, linked ELF, bare binary and tested MLO. No writes to firmware."""
import argparse,struct,hashlib,json,re,gzip
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--uboot',type=Path,required=True);p.add_argument('--images',type=Path,required=True);p.add_argument('--native',type=Path,required=True);a=p.parse_args();u=a.uboot
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def elf(path):
 b=path.read_bytes();h=struct.unpack_from('<16sHHIIIIIHHHHHH',b);assert b[:6]==b'\x7fELF\x01\x01'and h[2]==40
 ss=[struct.unpack_from('<IIIIIIIIII',b,h[6]+i*h[11])for i in range(h[12])];st=ss[h[13]];names=b[st[4]:st[4]+st[5]]
 z=lambda blob,n:blob[n:blob.index(0,n)].decode();sections={z(names,s[0]):s for s in ss};symbols={}
 for s in ss:
  if s[1]!=2:continue
  strings=ss[s[6]];blob=b[strings[4]:strings[4]+strings[5]]
  for off in range(s[4],s[4]+s[5],s[9]):
   name,value,size,info,other,index=struct.unpack_from('<IIIBBH',b,off)
   if name and index<len(ss):symbols[z(blob,name)]=(value,size,index)
 def get(name):
  value,size,index=symbols[name];s=ss[index];return b[s[4]+value-s[3]:s[4]+value-s[3]+size],value
 return get,sections
obj=u/'spl/board/abse/am3354_cm4/board.o';linked=u/'spl/u-boot-spl';go,so=elf(obj);gl,sl=elf(linked);bare=(u/'spl/u-boot-spl.bin').read_bytes();mlo=(a.images/'MLO').read_bytes();assert mlo.endswith(bare);base=sl['.text'][3];literal={}
for name in('io','emif','data','cmd'):
 ob,_=go(name);lb,address=gl(name);assert ob==lb;offset=address-base;assert bare[offset:offset+len(lb)]==lb;literal[name]={'addressHex':hex(address),'bareBinaryOffset':offset,'bytesHex':lb.hex(),'sha256':hashlib.sha256(lb).hexdigest(),'words':list(struct.unpack('<'+'I'*(len(lb)//4),lb))}
source=u/'board/abse/am3354_cm4/board.c';s=source.read_text()
fields=lambda text,structure: re.findall(r'\bu32\s+(\w+)\s*;',text.split('struct '+structure+' {',1)[1].split('};',1)[0])
emfields=fields((u/'arch/arm/include/asm/emif.h').read_text(),'emif_regs');assert len(emfields)*4==len(bytes.fromhex(literal['emif']['bytesHex']));emif=dict(zip(emfields,literal['emif']['words']))
ioNames=['cm0ioctl','cm1ioctl','cm2ioctl','dt0ioctl','dt1ioctl'];assert literal['io']['words'][:5]==[0x18b]*5
for name in ioNames:assert re.search(r'\.'+name+r'\s*=\s*0x18b',s)
for name in('sdram_config','ref_ctrl','sdram_tim1','sdram_tim2','sdram_tim3','zq_config','emif_ddr_phy_ctlr_1'):
 m=re.search(r'\.'+name+r'\s*=\s*(0x[0-9a-fA-F]+)',s);assert m and int(m[1],16)==emif[name]
nb=a.native.read_bytes();nb=gzip.decompress(nb)if nb[:2]==b'\x1f\x8b'else nb;assert hashlib.sha256(nb).hexdigest()=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6';board=json.loads(nb);parts={r['name']:r for r in board if r['type']=='source_component'};assert parts['U_DDR']['manufacturer_part_number']=='MT41K512M16VRP-107 IT:P';rext=parts['R_VTP']['resistance'];rzq=parts['R_ZQ']['resistance'];assert rext==49.9 and rzq==240
cfg=emif['sdram_config'];ref=emif['ref_ctrl'];nom=(cfg>>24)&7;dyn=(cfg>>21)&3;drive=(cfg>>18)&3
mr1=((nom>>2)&1)<<9|((nom>>1)&1)<<6|(nom&1)<<2|((drive>>1)&1)<<5|(drive&1)<<1|((cfg>>20)&1)
mr2=dyn<<9|((ref>>29)&1)<<7|((ref>>28)&1)<<6|((cfg>>16)&3)<<3|((ref>>24)&7)
assert (mr1,mr2)==(4,0x400);io=0x18b;addr=io&7;clk=(io>>5)&7;sr=(io>>3)&3;c_sr=(io>>8)&3;factors=[1.6,1.33,1.14,1,.88,.8,.73,.67];assert(addr,clk,sr,c_sr)==(3,4,1,1)
# Bind the compiled PLL table's 24MHz row, not just its source comment.
pll,paddr=gl('dpll_ddr3_400MHz');assert len(pll)==64;row=list(struct.unpack_from('<IIbbbbb3x',pll,16));assert row==[50,2,1,-1,-1,-1,-1];mhz=24*row[0]/(row[1]+1)/row[2];assert mhz==400
rows=9+((cfg>>7)&7);columns=8+(cfg&7);banks=1<<((cfg>>4)&7);width=32>>((cfg>>14)&3);ranks=1+((cfg>>3)&1);capacity=(1<<rows)*(1<<columns)*banks*(width//8)*ranks;assert (rows,columns,banks,width,ranks,capacity)==(16,10,8,16,1,1073741824)
report=json.loads((a.images/'bsp-validation.json').read_text());assert report['passed']and len(report['checks'])==107 and H(a.images/'MLO')==report['artifacts']['MLO']['sha256'] and H(a.images/'u-boot.img')==report['artifacts']['u-boot.img']['sha256']
paths=[source,obj,linked,u/'spl/u-boot-spl.bin',a.images/'MLO',a.images/'u-boot.img',u/'.config',u/'arch/arm/include/asm/emif.h',u/'arch/arm/include/asm/arch-am33xx/ddr_defs.h',u/'arch/arm/mach-omap2/am33xx/ddr.c',u/'arch/arm/mach-omap2/am33xx/emif4.c',u/'arch/arm/mach-omap2/am33xx/clock_am33xx.c']
r={'passed':True,'scope':'Exact current MS107 compiled boot configuration; no hardware readback/calibration and no firmware/native changes. Ron numbers are TRM nominal factor models, not calibrated PVT guarantees.','nativeSha256':hashlib.sha256(nb).hexdigest(),'sourceParts':{n:parts[n]for n in('U_DDR','R_VTP','R_ZQ')},'inputSha256':{str(x):H(x)for x in paths},'compiledLiterals':literal,'emifFields':{k:hex(v)for k,v in emif.items()},'modeRegisters':{'MR1hex':hex(mr1),'MR2hex':hex(mr2),'RTTnomCode':nom,'dynamicODTcode':dyn,'DRAMdriveCode':drive,'RTTnomOhm':rzq/4,'RTTwriteDynamicOhm':rzq/2,'DRAMreadDriveNominalOhm':rzq/6,'writeModelLimitation':'120ohm is active dynamic-write window only; nominal60ohm/turn-on/off/turnaround states require separate timing/behavior modeling.'},'processorIO':{'registerHex':'0x18b','allFiveIORegistersAgree':True,'addrDataImpedanceCode':addr,'clockDqsImpedanceCode':clk,'addrDataNominalOhm':rext*factors[addr],'clockDqsNominalOhm':rext*factors[clk],'slewCode':sr,'clockSlewCode':c_sr,'slewName':'Slow','numericRiseFallGuaranteeEstablished':False},'geometry':{'rowAddressBits':rows,'columnAddressBits':columns,'banks':banks,'dataWidthBits':width,'ranks':ranks,'computedPhysicalCapacityBytes':capacity,'old5332RowBits':9+((0x61c05332>>7)&7),'scope':'Field decode agrees with exact two4Gb-x8 single-rank TwinDie part; row field applicability depends on selected bank/address mapping. Runtime1GiB alias/data test is compiled, not executed.'},'clock':{'oscillatorMHz':24,'compiledPll24MHzRow':row,'pllSymbolAddressHex':hex(paddr),'DDRclockMHz':mhz,'dataRateMTps':mhz*2,'boardOscillatorOrJitterMeasured':False},'MLOcontainsExactBareSPL':True,'sourceObjectLinkedElfBareAndMLOconstantsAgree':True,'hardwareTested':False,'firmwareChanged':False};print(json.dumps(r,indent=2))
