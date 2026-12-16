from pathlib import Path
import json,tempfile,importlib.util,hashlib,copy
P=Path('/workspace/hdmi-baseline/handoff/hdmi-55x40/vip699-reduction-peer');s=importlib.util.spec_from_file_location('reader_test',P/'read-independent.py');q=importlib.util.module_from_spec(s);s.loader.exec_module(q);model=Path('/workspace/hdmi-ms-common4f-vip699');m=json.loads((model/'receipt.json').read_text());runSha='348a1c5ca1a305332f9acfba3833751db6413b53a2eb327ef64a6e63b2fa99de';names=[v['name'] for v in m['sourceAndReceiverPorts']];base={'exitCode':0,'guardStop':None,'steps':95934,'nativeSha256':m['nativeSha256'],'modelDeckSha256':m['deckSha256'],'runDeckSha256':runSha,'filesSha256':{n+'_'+k:'never-read-dummy' for n in names for k in ('P_ut','N_ut','P_it','N_it')}};inp={k:base[k] for k in ['steps','nativeSha256','modelDeckSha256','runDeckSha256']};recipe={'steps':95934,'modelDirectory':str(model),'modelDeckSha256':m['deckSha256'],'deckSha256':runSha};out=[]
for label in ['coupled-wrong-run-SHA','missing-metadata-hashes','short61318-completion','guard-stopped']:
 with tempfile.TemporaryDirectory(prefix='synthetic-normal-reader-negative-') as t:
  d=Path(t);r=copy.deepcopy(base);i=dict(inp);p=dict(recipe)
  if label=='coupled-wrong-run-SHA':r['runDeckSha256']=i['runDeckSha256']=p['deckSha256']='bad-coupled-run'
  if label=='short61318-completion':r['steps']=61318
  if label=='guard-stopped':r['guardStop']='synthetic_guard'
  for name,v in [('run.json',r),('input.json',i),('runtime.recipe.json',p)]: (d/name).write_text(json.dumps(v))
  (d/'solver.log').write_text('SYNTHETIC negative fixture only. Time for 95934 iterations\n');output=d/'must-not-exist.json'
  old=q.load;q.load=lambda p:(_ for _ in ()).throw(AssertionError('RAW_READ_REACHED'))
  try:q.run_capture(d,model)
  except AssertionError as exc:assert str(exc)!='RAW_READ_REACHED';reason=str(exc)
  else:raise AssertionError('control accepted')
  finally:q.load=old
  assert not output.exists();out.append({'fixture':label,'rejectedBeforeAnyRawProbeRead':True,'assertion':reason})
Path('/workspace/hdmi-pending-packet-peer/reader-hardening-controls.json').write_text(json.dumps({'passed':True,'syntheticNegativeFixturesOnly':True,'controls':out,'noActualDutRunJsonOrRawFilesWritten':True,'arithmeticChanged':False,'readerSha256':hashlib.sha256((P/'read-independent.py').read_bytes()).hexdigest()},indent=2)+'\n');print('PASS4normal-reader completion/provenance negatives before raw read')
