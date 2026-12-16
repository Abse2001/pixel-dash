import json,gzip,hashlib,re,math
from pathlib import Path
p=Path('/workspace/hdmi-ms-bga-review');raw=gzip.decompress(Path('/workspace/hdmi-ms-connector-paste-v1/candidate.circuit.json.gz').read_bytes());H=lambda b:hashlib.sha256(b).hexdigest();assert H(raw)=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6';r=json.loads(raw);ss={q['name']:q for q in r if q['type']=='source_component'};pp={q['source_port_id']:q for q in r if q['type']=='pcb_port'and'source_port_id'in q};pads={q['pcb_port_id']:q for q in r if q['type']=='pcb_smtpad'and'pcb_port_id'in q};sp={name:{q['name']:q for q in r if q['type']=='source_port'and q['source_component_id']==ss[name]['source_component_id']}for name in ['U1','U_DDR']};cs={n:next(q for q in r if q['type']=='pcb_component'and q.get('source_component_id')==ss[n]['source_component_id'])for n in sp};cpu=json.load(open('/workspace/hdmi-baseline/source/pipeline/module/cm4/am3354-balls.json'));text=Path('/workspace/hdmi-ms-ddr-config-review/am3354.txt').read_text();primary={m[1]:m[2]for m in re.findall(r'^([A-Z]+[0-9]+)\s+([A-Z]+[0-9]+)\s+(DDR_\w+)\s+',text,re.M)};assert all(cpu[k]==v for k,v in primary.items());assert len(primary)==52
ramrows='A B C D E F G H J K L M N P R T'.split();table=['VDDQ DQ13 DQ15 DQ12 VDDQ VSS','VSSQ VDD VSS UDQS# DQ14 VSSQ','VDDQ DQ11 DQ9 UDQS DQ10 VDDQ','VSSQ VDDQ UDM DQ8 VSSQ VDD','VSS VSSQ DQ0 LDM VSSQ VDDQ','VDDQ DQ2 LDQS DQ1 DQ3 VSSQ','VSSQ DQ6 LDQS# VDD VSS VSSQ','VREFDQ VDDQ DQ4 DQ7 DQ5 VDDQ','NC VSS RAS# CK VSS NC','ODT VDD CAS# CK# VDD CKE','NC CS# WE# A10/AP ZQ NC','VSS BA0 BA2 A15 VREFCA VSS','VDD A3 A0 A12/BC# BA1 VDD','VSS A5 A2 A1 A4 VSS','VDD A7 A9 A11 A6 VDD','VSS RESET# A13 A14 A8 VSS'];ram={row+str(col):f for row,vals in zip(ramrows,table)for col,f in zip([1,2,3,7,8,9],vals.split())};assert len(ram)==96
key=lambda n,ball:sp[n][ball].get('subcircuit_connectivity_map_key');cpuKeys={v:key('U1',k)for k,v in cpu.items()if k in sp['U1']};vddkeys={key('U1',k)for k,v in cpu.items()if v=='VDDS_DDR'};gndkeys={key('U1',k)for k,v in cpu.items()if v=='VSS'};assert len(vddkeys)==len(gndkeys)==1
checks=[]
for ball,f in ram.items():
 k=key('U_DDR',ball);expected=None;role=f
 if f in ['VDD','VDDQ']:expected=next(iter(vddkeys))
 elif f in ['VSS','VSSQ']:expected=next(iter(gndkeys))
 elif f in ['VREFDQ','VREFCA']:expected=cpuKeys['DDR_VREF']
 elif f=='NC':assert k is None
 elif f=='ZQ':
  rz=ss.get('R_ZQ');zks={q.get('subcircuit_connectivity_map_key')for q in r if q['type']=='source_port'and q['source_component_id']==rz['source_component_id']};assert k in zks and k not in gndkeys
 else:
  trans={'UDQS':'DQS1','UDQS#':'DQSn1','LDQS':'DQS0','LDQS#':'DQSn0','UDM':'DQM1','LDM':'DQM0','CS#':'CSn0','CK#':'CKn','RAS#':'RASn','CAS#':'CASn','WE#':'WEn','RESET#':'RESETn','A10/AP':'A10','A12/BC#':'A12'};f2=trans.get(f,'D'+f[2:]if f.startswith('DQ')else f);expected=cpuKeys['DDR_'+f2]
 if expected is not None and not role.startswith('DQ'):assert k==expected,(ball,role,k,expected)
 checks.append({'ball':ball,'primaryFunction':role,'sourcePortId':sp['U_DDR'][ball]['source_port_id'],'netKey':k,'roleMatched':expected is None or k==expected,'actualCpuFunctionsOnNet':[f for b,f in cpu.items()if key('U1',b)==k]if k is not None else[]})
mismatches=[q for q in checks if not q['roleMatched']];assert [(q['ball'],q['primaryFunction'],q['actualCpuFunctionsOnNet'])for q in mismatches]==[('F8','DQ3',['DDR_D7']),('H7','DQ7',['DDR_D3'])]
# Exact inherited 3<->7 bijection, same lower byte/mask/strobe; not analog calibration.
perm=list(range(16));perm[3],perm[7]=7,3
sw=lambda w:sum(((w>>i)&1)<<perm[i]for i in range(16))
assert all(sw(sw(w))==w for w in range(65536));assert all(i//8==perm[i]//8 for i in range(16))
geom=[]
for name in sp:
 rows='A B C D E F G H J K L M N P R T U V'.split()if name=='U1'else ramrows;assert len(sp[name])==(324 if name=='U1'else 96)
 for ball,s in sp[name].items():
  m=re.fullmatch(r'([A-Z]+)(\d+)',ball);i=rows.index(m[1]);j=int(m[2])-1
  x=(j-8.5)*.8 if name=='U1'else(7.5-i)*.8;y=(8.5-i)*.8 if name=='U1'else-(j-4)*.8
  port=pp[s['source_port_id']];pad=pads[port['pcb_port_id']];err=math.hypot(port['x']-cs[name]['center']['x']-x,port['y']-cs[name]['center']['y']-y);assert err<.0002 and math.hypot(port['x']-pad['x'],port['y']-pad['y'])<1e-9;geom.append({'ref':name,'ball':ball,'expectedRelativeXYmm':[x,y],'actualXYmm':[port['x'],port['y']],'errorMm':err,'sourcePortId':s['source_port_id'],'padId':pad['pcb_smtpad_id']})
report={'nativeSha256':H(raw),'exactParts':{n:ss[n]['manufacturer_part_number']for n in sp},'placements':cs,'cpuPrimaryZCZDDRRowsMatched':52,'ramPrimary96BallRoleAudit':checks,'literalFunctionIndexMatches':94,'explicitInheritedWithinByteDQswizzle':mismatches,'all65536WordPermutationRoundtripsPass':True,'maskedByteMembershipPreserved':True,'all420PadCoordinatesAndSourceNamesMatched':geom,'cpuA1NativeCorner':'NW','ramA1NativeCorner':'NE','nativeTopBoth':True,'nativeOrCplChanged':False,'factoryLibraryZeroAngleKnown':False,'physicalAssemblyQualified':False};(p/'review.json').write_text(json.dumps(report,indent=2)+'\n');print('PASS420geometry/52CPUroles/94literalRAMroles+2explicitinheritedDQswizzle; no analog guarantee')
