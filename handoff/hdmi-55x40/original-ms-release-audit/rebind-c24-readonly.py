#!/usr/bin/env python3
"""In-memory original957 fitted/C24 identity experiment; never writes a native file."""
import argparse,copy,gzip,hashlib,json,runpy
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('repo',type=Path);p.add_argument('native',type=Path);p.add_argument('report',type=Path);a=p.parse_args();raw=gzip.decompress(a.native.read_bytes());assert hashlib.sha256(raw).hexdigest()=='957df71c175f9c67d2dd97b512df4e80b8bfc953c6a9f40359ce383131d4fbd8'
native=json.loads(raw);del raw;gen=a.repo/'source/pipeline/module/hdmi/prepare-pclk-assembly.py';m=runpy.run_path(str(gen));assert hashlib.sha256(gen.read_bytes()).hexdigest()=='a83616ce242e043e447d3fa5471f1cd248da83a8d1bd654dc519c338a5f22362'
def digest(r):return hashlib.sha256(json.dumps(r,separators=(',',':')).encode()).hexdigest()
expected={'1.8':'850e9f8cc33b0cdf3b561b5e075b5fe397d9cb824be2870e47b9d67b235aee33','3.3':'5f0dbdccd268ae7019fff969cc395c500adc8f9d9bc7bdc8e57471a0b83cc53e'};out={}
for voltage,ex in expected.items():
 board=copy.deepcopy(native);parts={r['name']:r for r in board if r['type']=='source_component'};comps={r['source_component_id']:r for r in board if r['type']=='pcb_component'};settings=m['TERMINATION_1V8'] if voltage=='1.8' else m['TERMINATIONS_3V3']['available-parts']
 m['set_resistor'](parts['R_LCD_PCLK_SRC'],settings['source'])
 for name,opt in {'R_LCD_TERM8':(180,'RC0201FR-07180RL','C138168'),'R_LCD_TERM10':(180,'RC0201FR-07180RL','C138168'),'R_LCD_TERM12_TRIAL':(196,'ERA1AEB1960C',None)}.items():m['set_resistor'](parts[name],opt)
 for name,v,mpn,sku in [('C_LCD_RC9',20,'0402CG200J500NT','C1554'),('C_LCD_RC11',18,'VJ0402A180JXXCW1BC',None),('C_SYSBOOT13_DAMP',27,'0402CG270J500NT','C1557')]:m['set_value'](parts[name],'capacitance',v*1e-12,f'{v}pF',mpn,sku)
 m['switch_gpio'](parts,comps,voltage);m['set_connector_paste'](board,parts,comps);m['add_network'](board,voltage,parts['R_LCD_PCLK_SRC'],settings);assert digest(board)==ex
 old=copy.deepcopy(parts['C_SYSBOOT13_DAMP']);beforePhysical=digest([r for r in board if r['type'].startswith(('pcb_','cad_'))]);m['set_value'](parts['C_SYSBOOT13_DAMP'],'capacitance',24e-12,'24pF','0402CG240J500NT','C285039');c24=digest(board);assert digest([r for r in board if r['type'].startswith(('pcb_','cad_'))])==beforePhysical
 after=copy.deepcopy(parts['C_SYSBOOT13_DAMP']);parts['C_SYSBOOT13_DAMP'].clear();parts['C_SYSBOOT13_DAMP'].update(old);assert digest(board)==ex
 out[voltage]=dict(stockFittedSha256=ex,proposedC24Sha256=c24,onlyChangedSourceComponentBefore=old,onlyChangedSourceComponentAfter=after,allPhysicalRecordsIdentical=True,physicalRowsSha256=beforePhysical,reversionExactlyRestoresArchivedFit=True,capOpenDcIdentityOnly=True,noFreshTransientOrReceiverPass=True)
solver=a.repo/'source/pipeline/module/check-rail-drop.py';body=solver.read_text();assert 'capacitance' not in body and 'C_SYSBOOT13_DAMP' not in body
result=dict(scope=__doc__,basisNativeSha256='957df71c175f9c67d2dd97b512df4e80b8bfc953c6a9f40359ce383131d4fbd8',generatorSha256=hashlib.sha256(gen.read_bytes()).hexdigest(),solverInspectedSha256=hashlib.sha256(solver.read_bytes()).hexdigest(),solverDoesNotReadChangedCapFields=True,archivedC24DiagnosticsActuallyUseNative='138766153574ef7a36b52b12600556353b05233cfd8835d6f6ee6189cccff4ae',variants=out,nativeFilesWritten=False,c24Adopted=False,manufacturingHold=True);a.report.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v['proposedC24Sha256']for k,v in out.items()}))
