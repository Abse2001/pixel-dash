"""Verify HDMI-board fabrication evidence against the native layout."""
from pathlib import Path
import argparse,csv,gzip,hashlib,io,json,os,re,subprocess,sys
from zipfile import ZipFile
R=Path(__file__).resolve().parent;ROOT=R.parents[2]
sys.path.insert(0,str(R/'hdmi'))
from model import b2p
parser=argparse.ArgumentParser()
parser.add_argument('--assembly-3v3',type=Path,required=True)
parser.add_argument('--assembly-1v8',type=Path,required=True)
parser.add_argument('--project',type=Path,required=True)
parser.add_argument('--project-manifest',type=Path,required=True)
parser.add_argument('--build-output',type=Path,required=True,help='Official CLI circuit output (.json or .json.gz)')
args=parser.parse_args();checks=[];artifacts={}
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def need(ok,message,*,stop_on_failure=True):
 checks.append(dict(passed=bool(ok),check=message))
 if not ok and stop_on_failure:raise ValueError(message)
def read(path):
 artifacts[str(path)]=sha(path)
 if path.suffix=='.gz':
  with gzip.open(path,'rt',encoding='utf-8') as stream:
   return json.load(stream)
 return json.loads(path.read_text())
try:
 inputs={k:sha(R/(k+'.json')) for k in ('plan','routes','pours')}
 circuit=sha(R/'dist/module.circuit.json');solver=sha(R/'check-rail-drop.py')
 q=read(R/'dist/native-check.json')
 need(q['passed'] and q['circuitSha256']==circuit and q['inputsSha256']==inputs and q['checkerSha256']==sha(R/'check.ts'),'Current native board checks pass')
 q=read(R/'dist/exact-native-connectivity.json')
 # Expected topology comes from the declared source intent, never a one-revision hash dispatch.
 native_records=json.loads((R/'dist/module.circuit.json').read_text())
 source_nets={r['name'] for r in native_records if r['type']=='source_net'}
 copper_nets={r['net_name'] for r in native_records if r['type'] in ('pcb_trace','pcb_via','pcb_copper_pour') and r.get('net_name')}
 expected_net_names=copper_nets-{n for n in copper_nets if n.startswith(('NC:','open:'))}
 expected_nets=len(expected_net_names)
 need(expected_nets>0 and {c['net'] for c in q['components']}==expected_net_names, 'Native connectivity covers every explicitly authored copper net')
 need(q['pass_'] and q['circuitSha256']==circuit and q['inputsSha256']==inputs and q['netCount']==expected_nets,
      f'All {expected_nets} functional nets connected without shorts on current copper')
 q=read(R/'dist/usb-device-isolation.json')
 need(q['passed'] and q['circuitSha256']==circuit and q['checkerSha256']==sha(R/'check-usb-device-isolation.py') and q['minimumCopperGapMm']>=.399999,'AM3354 analog USB-ID remains isolated from carrier pin101')
 q=read(R/'dist/hdmi-copper-delta.json')
 need(q['passed'] and q['circuitSha256']==circuit and q['checkerSha256']==sha(R/'check-hdmi-copper-delta.py'),'Full comparison with the pre-HDMI board: every trace, pad, via, pour and hole change is documented HDMI copper')
 result=subprocess.run([sys.executable,str(R/'check-ddr-measured.py')],capture_output=True,text=True)
 need(result.returncode==0,'Measured DDR rule (SI-proven 0.25 mm plane clearance) passes: '+result.stdout.strip()[-200:])
 result=subprocess.run([sys.executable,str(R/'check-rendered-freeze.py')],capture_output=True,text=True)
 need(result.returncode==0,'Native original physical lands remain frozen')
 routed=read(R/'hdmi/copper.json')
 plan=read(R/'plan.json')
 traces=[]; vias=[]
 for shape in routed['fixed']+routed['routed']:
  if shape['kind']=='via':
   x,y=b2p(shape['x'],shape['y'])
   vias.append(dict(name=f'V_HDMI_{len(vias)}',x=x,y=y,net=shape['net'],d=.3,hole=.1))
  else:
   pts=[dict(zip(('x','y'),b2p(*point))) for point in shape['pts']]
   traces.append(dict(net=shape['net'],layer=shape['layer'],w=shape['w'],pts=pts))
 need(bool(traces) and bool(vias) and plan['paths'][-len(traces):]==traces and
      [via for via in plan['vias'] if via['name'].startswith('V_HDMI_')]==vias,
      'LCD and TMDS geometry matches the current native board inputs')
 geometry_env = os.environ.copy()
 geometry_env.update(CARRIER_PLAN=str(R/'plan.json'), HDMI_COPPER=str(R/'hdmi/copper.json'))
 for script, description in (
  ('check-carrier.py', 'CM4 outline, alignment and underside clearances pass'),
  ('si/ddr_antipad.py', 'DDR reference-plane via impact is within limits'),
  ('si/lcd_si.py', 'LCD and TMDS signal-integrity checks pass'),
 ):
  result=subprocess.run([sys.executable,str(R/script)],env=geometry_env,capture_output=True,text=True)
  output=(result.stdout+result.stderr).strip().splitlines()
  detail=' | '.join(line for line in output if 'FAIL' in line or 'verdict' in line)
  need(result.returncode==0,description+(': '+(detail or ' | '.join(output[-3:])) if result.returncode else ''),
       stop_on_failure=script!='si/lcd_si.py')
 for gpio in ('3.3','1.8'):
  for carrier in ('3.3','1.8'):
   q=read(R/'dist'/f'rail-drop-{gpio}v-carrier-{carrier}v.json')
   need(q['scope']=='all' and not q.get('diagnosticOnly') and not q['dcFailures'] and q['circuitSha256']==circuit and q['solverSha256']==solver and q['pitchMm']<=.025 and q['mode']==gpio and q['carrierLoadRail']==carrier,f'Complete DC bounds: GPIO {gpio} V / carrier {carrier} V')
   regulator=q['rails'].get('HDMI_3V3',{})
   need(2.97<=regulator.get('lowDc',0)<=regulator.get('highDc',float('inf'))<=3.63
        and regulator.get('minimumInputDc',0)>=3.75 and regulator.get('minimumEnableDc',0)>=1.1,
        f'HDMI 3.3 V regulator and its input/enable headroom meet DC bounds: GPIO {gpio} V / carrier {carrier} V')
   for analog,minimum,maximum in [('HDMI_AVDD33',2.97,3.63),('HDMI_AVDD12',1.08,1.32)]:
    rail=q['rails'].get(analog,{})
    need(minimum<=rail.get('lowDc',0)<=rail.get('highDc',float('inf'))<=maximum,
         f'{analog} meets its filtered voltage range: GPIO {gpio} V / carrier {carrier} V')
 for carrier,scope in [('3.3','VIN_5V,VDD_3V3,GPIO_IO,CM4_3V3'),('1.8','CM4_1V8')]:
  suffix=hashlib.sha256(scope.encode()).hexdigest()[:10]
  q=read(R/'dist'/f'rail-drop-3.3v-carrier-{carrier}v-subset-{suffix}.json')
  need(q['scope']==scope and not q.get('diagnosticOnly') and not q['dcFailures'] and q['pitchMm']<=.0125 and q['circuitSha256']==circuit and q['solverSha256']==solver,f'Refined critical-rail DC bounds: carrier {carrier} V')
 archives=[]
 for gpio,directory in [('3.3',args.assembly_3v3),('1.8',args.assembly_1v8)]:
  audit=read(directory/'audit.json');archive=directory/'module-gerbers.zip'
  need(audit['passed'] and audit['archiveSha256']==sha(archive) and audit['circuitSha256']==circuit,f'Independent {gpio} V assembly CAM audit matches archive/current circuit')
  option=read(directory/'assembly-option.json');fitted='R_GPIO_3V3' if gpio=='3.3' else 'R_GPIO_1V8';omitted='R_GPIO_1V8' if gpio=='3.3' else 'R_GPIO_3V3'
  need(option['gpioVolts']==gpio and option['populate']==fitted and option['omit']==omitted,f'{gpio} V assembly option identifies one matching selector')
  bom=list(csv.DictReader(io.StringIO((directory/'bom.csv').read_text())))
  need(all(row['LCSC Part #'].strip() for row in bom),f'{gpio} V BOM has supplier codes for every line')
  populated={ref.strip() for row in bom for ref in row['Designator'].split(',')}
  cpl={row['Designator'].strip() for row in csv.DictReader(io.StringIO((directory/'cpl.csv').read_text()))}
  need(fitted in populated and omitted not in populated and populated==cpl,f'{gpio} V BOM/CPL populate exactly the chosen selector and same parts')
  artifacts[str(archive)]=sha(archive)
  with ZipFile(archive) as z:archives.append({Path(name).name:z.read(name) for name in z.namelist()})
 need(archives[0].keys()==archives[1].keys(),'Both assembly archives contain the same fabrication layers')
 def fabrication_payload(content):
  # Only export-time comments differ; keep every drawing/drill command exact.
  timestamps=(b'%TF.CreationDate,',b'G04 Created by tscircuit (builder) date ',b'; #@! TF.CreationDate,',b'; DRILL file {tscircuit} date ')
  return b'\n'.join(line for line in content.splitlines() if not line.startswith(timestamps))
 need(all(fabrication_payload(archives[0][name])==fabrication_payload(archives[1][name]) for name in archives[0] if 'Paste' not in name),'Assembly variants have identical copper, drills, outline and mask (generation timestamps excluded)')
 # This release uses JLC06101H-3313, listed at 1.03 mm finished. JLCPCB
 # limits its 0.10/0.20 mm multilayer via class to boards up to 1.00 mm.
 # https://jlcpcb.com/capabilities/pcb-capabilities
 plated_drill = archives[0]['drill-L1-L6.drl']
 drills = [float(size) for size in re.findall(rb'^T\d+C(\d+(?:\.\d+)?)\r?$', plated_drill, re.MULTILINE)]
 need(bool(drills) and b'METRIC' in plated_drill, 'Plated through-via drill file declares metric tool diameters')
 minimum_drill = min(drills)
 need(minimum_drill >= .15,
      f'JLCPCB standard multilayer via drill minimum on the 1.03 mm finished 3313 stack: '
      f'{minimum_drill:.3f} mm observed, 0.150 mm required', stop_on_failure=False)
 review=read(R/'dist/courtyard-exceptions.json')
 need(review['passed'] and review['circuitSha256']==circuit and review['checkerSha256']==sha(R/'check-courtyard-exceptions.py') and review['reviewedPairsSha256']==sha(R/'hdmi/reviewed-courtyard-pairs.txt'),'All reviewed courtyard overlaps pass the separate physical-body review')
 project=args.project;manifest=read(args.project_manifest)
 need(manifest['passed'] and manifest['entrypointKind']=='prebuilt-circuit-json' and manifest['nativeSha256']==circuit and manifest['checkerSha256']==sha(R/'tsx/package-build-only.py'),'Publication manifest matches the current accepted native layout and packager')
 allowed={'index.circuit.json','package.json','tscircuit.config.json'}
 need({q.name for q in project.iterdir() if q.is_file()}==allowed and not any(q.is_dir() for q in project.iterdir()),'Publication staging contains exactly three build files and no generated/fabrication directories')
 need(all(sha(project/name)==manifest['filesSha256'][name] for name in allowed),'All publication input hashes match the manifest')
 config=read(project/'tscircuit.config.json')
 need(config['mainEntrypoint']=='index.circuit.json','Published build entry uses the supported circuit-JSON path, preserving saved copper')
 original=json.loads((R/'dist/module.circuit.json').read_text());layout=json.loads((project/'index.circuit.json').read_text())
 omitted=[q for q in original if q['type']=='pcb_courtyard_overlap_error']
 need(len(omitted)==len(review['checks']) and omitted==manifest['omittedDiagnosticRecords'] and layout==[q for q in original if q['type']!='pcb_courtyard_overlap_error'],'All non-diagnostic native records are preserved exactly; only reviewed courtyard markers are omitted')
 built=read(args.build_output)
 need(built==layout,'Official tscircuit CLI build output preserves every publication record exactly')
 need(sha(ROOT/'index.circuit.json')==sha(project/'index.circuit.json') and read(ROOT/'tscircuit.config.json')['mainEntrypoint']=='index.circuit.json','GitHub root layout and active entry point match the validated publication')
 need(read(R/'dist/ddr-validation.json')['pass'],'Retained DDR solver validation passes')
 ddr_env = os.environ.copy()
 for override in ('NB', 'NETS', 'DQ_BITS', 'SKEW_ONLY', 'PER_NET'):
  ddr_env.pop(override, None)
 ddr_env.update(DDR_STACKUP='JLC06101H-3313', OPENBLAS_NUM_THREADS='1')
 ddr_model = R/'si/ddr_si3.py'
 ddr_result = subprocess.run([sys.executable, str(ddr_model)], env=ddr_env, capture_output=True, text=True)
 ddr_log = R/'dist/jlc06101h-3313-ddr-release.log'
 ddr_log.write_text(ddr_result.stdout + ddr_result.stderr)
 for dependency in (ddr_model, R/'si/zo_fd.py', R/'ddr/ddr-cpu-ram.routed.json', R/'ddr/net-names.json', ddr_log):
  artifacts[str(dependency)] = sha(dependency)
 verdicts = [line for line in ddr_result.stdout.splitlines() if line.startswith('RESULT: ')]
 need(ddr_result.returncode == 0 and len(verdicts) == 1 and verdicts[0].startswith('RESULT: PASS - '),
      'DDR signal integrity passes on JLC06101H-3313')
 q=read(R/'dist/linux-bsp-build.json')
 need(q['passed'] and q['checkerSha256']==sha(ROOT/'software/am3354-cm4/verify.py'),'Board-specific SPL/U-Boot, Linux, DTBs and SD image pass static build checks')
 need(all(sha(ROOT/'software/am3354-cm4'/name)==digest for name,digest in q['sourceFilesSha256'].items()),'BSP evidence matches all current software sources')
 need(not q['hardwareBootTested'] and not q['ddrPhyCalibrated'] and not q['productionQualified'],'Prototype evidence explicitly retains DDR calibration and first hardware boot requirements')
except Exception as exc:
 if not checks or checks[-1]['passed'] or checks[-1]['check']!=str(exc):
  checks.append(dict(passed=False,check=str(exc)))
passed=all(q['passed'] for q in checks)
report=dict(passed=passed,scope='local prototype fabrication readiness; hardware startup/transient/thermal/DDR qualification remains required',checks=checks,artifactsSha256=artifacts)
(R/'dist/order-readiness-hdmi.json').write_text(json.dumps(report,indent=2)+'\n')
for q in checks:print(('PASS ' if q['passed'] else 'FAIL ')+q['check'],flush=True)
print('READY FOR LOCAL PROTOTYPE FABRICATION PACKAGE' if passed else 'MANUFACTURING HOLD REMAINS',flush=True)
raise SystemExit(0 if passed else 1)
