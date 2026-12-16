#!/usr/bin/env python3
"""Read the exact independently compiled MS107 literal receipt; no firmware writes."""
import hashlib,json,argparse
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--compiled',type=Path,default=Path(__file__).resolve().parents[1]/'ms-ddr-configuration/compiled-configuration.json');a=p.parse_args();b=a.compiled.read_bytes();assert hashlib.sha256(b).hexdigest()=='e59fe6658cd4e8df194524920ffb14442ba0584b0938b29f87a9e786f25ace0c';r=json.loads(b);assert r['sourceObjectLinkedElfBareAndMLOconstantsAgree'] and r['clock']['DDRclockMHz']==400
f={k:int(v,16)for k,v in r['emifFields'].items()};assert [f[k]for k in ('sdram_tim1','sdram_tim2','sdram_tim3','ref_ctrl','zq_config')]==[0x0aaad4db,0x268f7fda,0x501f88bf,0x618,0x50074be4]
field=lambda v,lo,width:(v>>lo)&((1<<width)-1)
rows=[]
def add(reg,name,lo,width,minimum,rule='plusOne',unit='ns'):
 raw=field(f[reg],lo,width);cycles=(raw+1 if rule=='plusOne'else raw*128);ns=cycles*2.5;actual=cycles if unit=='cycles'else ns;rows.append(dict(parameter=name,register=reg,raw=raw,cycles=cycles,nanoseconds=ns,minimum=minimum,minimumUnit=unit,meetsMinimum=actual>=minimum))
for args in [('tRP',25,4,13.91),('tRCD',21,4,13.91),('tWR',17,4,15),('tRAS',12,5,34),('tRC',6,6,47.91)]:add('sdram_tim1',*args)
# TRM encodes the 8-bank tFAW/4 pacing in reg_t_rrd, not only the DRAM tRRD.
add('sdram_tim1','tFAW/4 pacing',3,3,7.5);add('sdram_tim1','tWTR',0,3,10)
for args in [('tXP',28,3,7.5),('tXSNR',16,9,270),('tXSRD',6,10,512,'plusOne','cycles'),('tRTP',3,3,10),('tCKE',0,3,7.5)]:add('sdram_tim2',*args)
add('sdram_tim3','tRFC',4,9,260);add('sdram_tim3','tZQCS',15,6,64,'plusOne','cycles');add('sdram_tim3','PHY DLL unlock',28,4,0,'times128')
z=f['zq_config'];cs=field(f['sdram_tim3'],15,6)+1;cl=cs*(field(z,16,2)+1);init=cl*(field(z,18,2)+1);ref=f['ref_ctrl'];interval=field(ref,0,16)*2.5
assert all(x['meetsMinimum']for x in rows)and cl>=256 and init>=512 and interval<=3900
out={'scope':'Compiled literal/command timing decode at ideal 400MHz; not measured DDR PHY or setup/hold qualification.','compiledReceiptSha256':hashlib.sha256(b).hexdigest(),'MLOsha256':'b32ea3c2a8fa7d1680aca0cd61140a97522297aa05bff5cbd0b3771d68b592b6','nativeSha256':r['nativeSha256'],'rows':rows,'clockNs':2.5,'CL':6,'CWL':5,'CLtimeNs':15,'allowedCL6CWL5clockNs':[2.5,3.3],'commandTimingMinimumsPass':True,'tFAWscheduledNs':4*(field(f['sdram_tim1'],3,3)+1)*2.5,'tRASmaxField':field(f['sdram_tim3'],0,4),'refreshIntervalNs':interval,'refreshMinimumClampCycles':8*field(f['sdram_tim3'],4,9)+field(f['sdram_tim1'],25,4)+field(f['sdram_tim1'],21,4)+20,'SRT':field(ref,29,1),'ASR':field(ref,28,1),'MR2hex':r['modeRegisters']['MR2hex'],'extendedTemperatureSelfRefreshEnabled':False,'ZQ':{'CS0enabled':bool(z&(1<<30)),'CS1enabled':bool(z&(1<<31)),'exitZQCLenabled':bool(z&(1<<28)),'dualCalibration':bool(z&(1<<29)),'shortCycles':cs,'longCycles':cl,'initCycles':init,'periodRefreshCount':z&65535,'periodMilliseconds':(z&65535)*interval/1e6},'reservedFields':{'TIM2bits27to25':field(f['sdram_tim2'],25,3),'TIM3bits27to24':field(f['sdram_tim3'],24,4),'TIM3bits23to21':field(f['sdram_tim3'],21,3),'TIM3bits14to13':field(f['sdram_tim3'],13,2)},'reservedFieldValidityEstablished':False,'hardwareReadback':False,'firmwareChanged':False}
print(json.dumps(out,indent=2))
