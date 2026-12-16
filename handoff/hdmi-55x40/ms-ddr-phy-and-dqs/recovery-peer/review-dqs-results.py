#!/usr/bin/env python3
"""Read only frozen DQS results and unchanged stock math; no numerical solver."""
import argparse,ast,gzip,hashlib,json,subprocess,sys
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('packet',type=Path);p.add_argument('stock',type=Path);p.add_argument('output',type=Path);a=p.parse_args();d=a.packet;H=lambda b:hashlib.sha256(b).hexdigest();files=json.loads((d/'manifest.json').read_text())
for n,proof in files.items():assert H((d/n).read_bytes())==proof['sha256'] and (d/n).stat().st_size==proof['bytes']
assert H(a.stock.read_bytes())=='da98d729e865eba63b7d137c24b7fdaf2f91dcef81e764c2799ecbf61c4e7772';src=d/'source/dqs_actual_ms.py';assert H(src.read_bytes())=='bc4a6e4c223cec65ce668f77f56a48ebb1752c36b8073c03d0df713c35678416';tree=ast.parse(src.read_text());assert not any(isinstance(q,(ast.FunctionDef,ast.AsyncFunctionDef)) for q in tree.body),'separate driver must import original math, not shadow it';imports=[q for q in tree.body if isinstance(q,ast.Import)];assert any(any(v.name=='ddr_si3' and v.asname=='m' for v in q.names) for q in imports)
text=gzip.decompress((d/'solver.log.gz').read_bytes()).decode();rows=json.loads(next(v for v in text.splitlines() if v.startswith('DQS_CASE_RESULTS ')).split(' ',1)[1]);stored=json.loads(gzip.decompress((d/'case-results.json.gz').read_bytes()));assert rows==stored
for q in rows['cases']:
 assert q['passed']==(q['validThroughFinalHalfperiodSamples'] and q['overV']<=.4 and q['underV']<=.4)
 assert q['minimumSettledTailPs']>0 and q['maxSettledThresholdPs']>=q['maxFirstThresholdPs']
summary=json.loads((d/'summary.json').read_text());computed={}
for mode in ['write','read']:
 qs=[q for q in rows['cases'] if q['mode']==mode];computed[mode]={'cases':len(qs),'maxSettledThresholdPs':max(q['maxSettledThresholdPs'] for q in qs),'minimumSettledTailPs':min(q['minimumSettledTailPs'] for q in qs),'maxOverV':max(q['overV'] for q in qs),'maxUnderV':max(q['underV'] for q in qs),'thresholdRecrossingObserved':any(q['thresholdRecrossingObserved'] for q in qs)}
assert summary['phase']==computed
validation=json.loads(subprocess.check_output([sys.executable,str(d/'check-dqs-completion.py'),str(d)],text=True));controls=json.loads(subprocess.check_output([sys.executable,str(d/'test-controls.py')],text=True));assert validation['cases']==52 and controls['allControlsPassed'];assert len(controls['controls'])==7
phase=json.loads((d/'compiled-phy-phase.json').read_text());assert phase['compiledDataWords']==[56,68,0,0,148,125];assert phase['clockMHz']==400 and phase['unitsPerCycle']==256
for key,val in [('readDqs',56),('writeDqs',68),('writeData',125)]:assert phase[key]['ratio']==val and phase[key]['idealShiftPs']==val/256*2500
r={'sourceSha256':H(src.read_bytes()),'reviewerSha256':H(Path(__file__).read_bytes()),'manifestFileCountVerified':len(files),'stockNumericalModuleImportedUnchanged':True,'allPrintedRowsEqualStored':True,'allRowPredicatesRecomputed':True,'summaryIndependentlyRecomputed':computed,'completionValidation':validation,'sevenControls':controls,'sourcePhaseBound':False,'pairedDqDqsSetupHoldQualified':False,'physicalPvtQualification':False,'solverExecutedByReviewer':False,'scope':'Four actual-leg matched symmetric pair templates, not one jointly reconstructed unequal-leg pair. Write .32V differential from AC160; read .32V engineering comparison. Source 200/150ps and CPU 2.5pF assumptions remain unguaranteed. Phase tap fractions are initial programming, not calibrated pin launch/capture.'};a.output.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
