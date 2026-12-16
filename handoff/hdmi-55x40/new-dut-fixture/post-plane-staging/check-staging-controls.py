from pathlib import Path
import subprocess,tempfile,json,sys,hashlib
R=Path('/workspace/hdmi-baseline');P=R/'handoff/hdmi-55x40/new-dut-fixture/post-plane-staging';base=[sys.executable,str(P/'stage.py')];goodparent='/workspace/hdmi-ms-common4f-grounded-ep-full/deck.xml.gz';goodop='/workspace/hdmi-ms-common4f-post-plane-memfd-v3/operator_dump.vtr';rows=[]
for name in ['wrong-parent','wrong-operator','existing-stage']:
 with tempfile.TemporaryDirectory(prefix='stage-negative-')as t:
  d=Path(t);bad=d/'bad';bad.write_bytes(b'SYNTHETIC INVALID INPUT');out=d/'must-not-exist';parent=str(bad)if name=='wrong-parent'else goodparent;op=str(bad)if name=='wrong-operator'else goodop
  if name=='existing-stage':out.mkdir()
  q=subprocess.run(base+['--parent-ep-gzip',parent,'--operator',op,'--output',str(out)],capture_output=True,text=True);assert q.returncode!=0
  assert not(out/'staging-receipt.json').exists();assert not out.exists()or not list(out.iterdir());rows.append({'case':name,'exitCode':q.returncode,'noStagedOutputOrReceipt':True})
stage=Path('/workspace/hdmi-post-plane-portable-stage-test');receipt=json.loads((stage/'staging-receipt.json').read_text());assert receipt['loaderImportsPassed']and not receipt['solverOrRunnerExecuted']and not receipt['fullXmlReconstructed'];(P/'actual-stage-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');(P/'negative-controls.json').write_text(json.dumps({'controls':rows,'stagerSha256':hashlib.sha256((P/'stage.py').read_bytes()).hexdigest(),'successfulStageRegularFileBytes':sum(x.stat().st_size for x in stage.rglob('*')if x.is_file()and not x.is_symlink()),'noXMLReconstructionOrEM':True},indent=2)+'\n');print('PASS3stagerfailclosed controls; purehelperimports pass')
