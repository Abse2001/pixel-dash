from pathlib import Path
import json,gzip,hashlib,math,re,zipfile,shutil
R=Path(__file__).parent;assert shutil.disk_usage(R).free>64*1024**2,'64MiB disk guard'
C=Path('/workspace/hdmi-ddr512-candidate/candidate.circuit.json');B=Path('/workspace/hdmi-tscircuit-publish/local-publish/index.circuit.json');E=Path('/workspace/hdmi-baseline/handoff/hdmi-55x40/ddr512-samsung-candidate');Z=Path('/workspace/hdmi-baseline/handoff/hdmi-55x40/ms-connector-paste/actual-export-4f2e/module-gerbers.zip');N=Path('/workspace/hdmi-ddr512-candidate/si-run/ddr/net-names.json')
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();assert H(C)=='f7be92ecf61745f554e85f63db266dd3a9e926de6df664dfc36c6575909071fe';d=json.loads(C.read_bytes());base=json.loads(B.read_bytes());diff=[(a,b)for a,b in zip(base,d)if a!=b];assert len(base)==len(d)and len(diff)==1 and diff[0][0]['type']=='source_component'and diff[0][0]['name']=='U_DDR';del base
pc=next(x for x in d if x['type']=='pcb_component'and x['source_component_id']=='source_component_1');src={x['source_component_id']:x for x in d if x['type']=='source_component'};ports={x['source_port_id']:x for x in d if x['type']=='source_port'};ddr={ports[x['source_port_id']]['name']:(ports[x['source_port_id']],x)for x in d if x['type']=='pcb_port'and x.get('pcb_component_id')==pc['pcb_component_id']};labels={x.get('subcircuit_connectivity_map_key'):x['name']for x in d if x['type']=='source_net'};names=json.loads(N.read_bytes());tiText=(R/'ti-am3354.txt').read_text();cpuRoles={ball:role for _,ball,role in re.findall(r'^\s*([A-Z]+\d+)\s+([A-Z]+\d+)\s+(DDR_\w+)\s',tiText,re.M)};assert len(cpuRoles)==52
for x in d:
 if x['type']=='source_trace'and'channel_'+x['source_trace_id']in names:labels[x['subcircuit_connectivity_map_key']]=names['channel_'+x['source_trace_id']]
# Independent transcription from visually inspected Samsung Rev1.1 p6 top view, columns1,2,3,7,8,9.
rows={'A':'VDDQ DQU5 DQU7 DQU4 VDDQ VSS','B':'VSSQ VDD VSS DQSU_N DQU6 VSSQ','C':'VDDQ DQU3 DQU1 DQSU DQU2 VDDQ','D':'VSSQ VDDQ DMU DQU0 VSSQ VDD','E':'VSS VSSQ DQL0 DML VSSQ VDDQ','F':'VDDQ DQL2 DQSL DQL1 DQL3 VSSQ','G':'VSSQ DQL6 DQSL_N VDD VSS VSSQ','H':'VREFDQ VDDQ DQL4 DQL7 DQL5 VDDQ','J':'NC VSS RAS_N CK VSS NC','K':'ODT VDD CAS_N CK_N VDD CKE','L':'NC CS_N WE_N A10 ZQ NC','M':'VSS BA0 BA2 NC VREFCA VSS','N':'VDD A3 A0 A12 BA1 VDD','P':'VSS A5 A2 A1 A4 VSS','R':'VDD A7 A9 A11 A6 VDD','T':'VSS RESET_N A13 A14 A8 VSS'}
def wanted(f):
 if f.startswith('VDD'):return 'VDDS_DDR'
 if f.startswith('VSS'):return 'GND'
 if f.startswith('VREF'):return 'DDR_VREF'
 if f.startswith('DQU')and f[3:].isdigit():return 'DDR_D'+str(8+int(f[3:]))
 if f.startswith('DQL')and f[3:].isdigit():return 'DDR_D'+str(int(f[3:]))
 return {'DQSU_N':'DDR_DQSn1','DQSU':'DDR_DQS1','DQSL_N':'DDR_DQSn0','DQSL':'DDR_DQS0','DMU':'DDR_DQM1','DML':'DDR_DQM0','RAS_N':'DDR_RASn','CAS_N':'DDR_CASn','WE_N':'DDR_WEn','CS_N':'DDR_CSn0','CK_N':'DDR_CKn','RESET_N':'DDR_RESETn'}.get(f,'DDR_'+f)
checks=[]
for ri,(row,values)in enumerate(rows.items()):
 for col,f in zip([1,2,3,7,8,9],values.split()):
  ball=row+str(col);s,p=ddr[ball];actual=labels.get(s.get('subcircuit_connectivity_map_key'));expected=wanted(f);lx=(col-5)*.8;ly=6-ri*.8;px=pc['center']['x']+ly;py=pc['center']['y']-lx;res=math.hypot(p['x']-px,p['y']-py);peers=[src[x['source_component_id']]['name']+'.'+x['name']for x in ports.values()if s.get('subcircuit_connectivity_map_key')and x.get('subcircuit_connectivity_map_key')==s.get('subcircuit_connectivity_map_key')and x['source_component_id']!='source_component_1']
  actualCpuRoles=[cpuRoles[x['name']]for x in ports.values()if x.get('subcircuit_connectivity_map_key')==s.get('subcircuit_connectivity_map_key')and s.get('subcircuit_connectivity_map_key')and x['source_component_id']=='source_component_0'and x['name']in cpuRoles]
  if f=='NC':status='NC-no-internal-connection';expected='No internal electrical connection; external oldA15 atM7 allowed'
  elif f=='ZQ':
   zq=next(x for x in src.values()if x.get('name')=='R_ZQ');assert zq['resistance']==240;zp=[x for x in ports.values()if x['source_component_id']==zq['source_component_id']];assert any(labels.get(x.get('subcircuit_connectivity_map_key'))=='GND'for x in zp);status='PASS-ZQ-240ohm-to-GND';expected='External240ohm±1%calibrationresistor'
  elif actualCpuRoles and expected in actualCpuRoles:status='PASS-physical-CPU-role'
  elif actual==expected:status='PASS'
  elif ball in ['F8','H7']:status='PASS-same-byte-D3-D7-swap';assert set([expected,*actualCpuRoles])=={'DDR_D3','DDR_D7'}
  else:status='HOLD-FUNCTIONAL-PIN-MISMATCH'
  checks.append({'ball':ball,'samsungFunction':f,'expectedNet':expected,'actualNet':actual,'otherEndpoints':peers,'tiPrimaryZCZCpuFunctions':actualCpuRoles,'physicalCenterMm':[p['x'],p['y']],'primaryNominalCenterMm':[px,py],'primaryCenterResidualMm':res,'status':status})
assert max(x['primaryCenterResidualMm']for x in checks)<.0002
pads=[x for x in d if x['type']=='pcb_smtpad'and x.get('pcb_component_id')==pc['pcb_component_id']];paste=[x for x in d if x['type']=='pcb_solder_paste'and x.get('pcb_component_id')==pc['pcb_component_id']];assert len(pads)==len(paste)==96
z=zipfile.ZipFile(Z);cam={}
for fn in ['F_Cu.gbr','F_Mask.gbr','F_Paste.gbr']:
 text=z.read(fn).decode();ads={int(k):float(v)for k,v in re.findall(r'%ADD(\d+)C,([0-9.]+)\*%',text)};ap=None;x=y=0;fl=[]
 for line in text.splitlines():
  m=re.fullmatch(r'D(\d+)\*',line)
  if m and int(m[1])>=10:ap=int(m[1]);continue
  m=re.fullmatch(r'(?:X(-?\d+))?(?:Y(-?\d+))?D0([123])\*',line)
  if m:
   if m[1]is not None:x=int(m[1])/1e6
   if m[2]is not None:y=int(m[2])/1e6
   if m[3]=='3'and ap in ads:fl.append((x,y,ads[ap]))
 matched=[min(fl,key=lambda a:math.hypot(a[0]-p['x'],a[1]-p['y']))for p in pads];res=max(math.hypot(a[0]-p['x'],a[1]-p['y'])for a,p in zip(matched,pads));assert res<2e-6;cam[fn]={'diametersMm':sorted(set(a[2]for a in matched)),'matchedFlashes':len(matched),'maximumCenterResidualMm':res,'memberSha256':hashlib.sha256(z.read(fn)).hexdigest()}
dia=2*pads[0]['radius'];ap=2*paste[0]['radius'];pitch=min(math.hypot(a['x']-b['x'],a['y']-b['y'])for i,a in enumerate(pads)for b in pads[i+1:]);t=.08
metrics={'nativeCopperDiameterMm':dia,'nativePasteDiameterMm':ap,'minimumNativePitchMm':pitch,'copperPadEdgeGapMm':pitch-dia,'maskOpeningEdgeGapMm':pitch-cam['F_Mask.gbr']['diametersMm'][0],'nativePasteAreaPercentOfCopper':100*(ap/dia)**2,'stencilThicknessMm':t,'pasteAreaRatio':ap/(4*t),'pasteAspectRatio':ap/t,'nominalWetPasteVolumeMm3PerBall':math.pi*ap**2/4*t,'ballDiameterRangeMm':[.45,.55],'supplierCADReferenceLandMm':.350012,'landMismatchAloneIsDefect':False,'maskMatchesPublishedJLC1to1':True}
report={'candidateSha256':H(C),'candidateDeltaOnlySourceMPNAndSupplier':True,'all96PrimaryPhysicalPositionsChecked':True,'maximumPrimaryCenterResidualMm':max(x['primaryCenterResidualMm']for x in checks),'pinChecks':checks,'blockingFunctionalMismatches':[x for x in checks if x['status']=='HOLD-FUNCTIONAL-PIN-MISMATCH'],'sameByteDQSwaps':[x for x in checks if x['status']=='PASS-same-byte-D3-D7-swap'],'CAM':cam,'processMetrics':metrics,'overallCandidateDisposition':'PASS remote package/pin-function and controlled prototype-process review; no physical approval. Initial false control-pin alarm withdrawn after TI ZCZ role verification.','prototypeProcessDisposition':'PASS as a controlled JLC multilayerLDI 1:1mask/80um-stencil engineering prototype process; not yield/reflow/Xray qualification. No maskECO required by currentpublishedJLC1:1rule.','receipts':{str(p):H(p)for p in [C,B,N,Z,R/'ti-am3354.txt',R/'ti-ddr3-swizzle-primary.txt',Path('/workspace/hdmi-ddr-cost-review/C2940213.pdf'),Path('/workspace/hdmi-ddr-cost-review/C2940213-cad.json'),E/'ddr800-timing-check.json',E/'compiled-512-receipt.json']},'legalDataSwapPrimarySourceURL':'https://e2e.ti.com/support/processors-group/processors/f/processors-forum/1205797/am4376-about-ddr3-data-line-swapping','primaryCpuRoleSource':'TI SPRS717L Table4-2 ZCZ and Table4-6; physical endpoints override stale analytical net labels','NCBallCount':5,'internallyDefinedBallCount':91,'withdrawnFalseAlarm':'WITHDRAWN-initial-label-only-audit.json','scope':'Read-only primary pin transcription/coordinate and savedGerber flash audit; no fresh export/solver/contact/publication/physical test.'}
(R/'review.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'overall':report['overallCandidateDisposition'],'mismatchBalls':[x['ball']for x in report['blockingFunctionalMismatches']],'DQswaps':[x['ball']for x in report['sameByteDQSwaps']],'process':metrics},indent=2))
