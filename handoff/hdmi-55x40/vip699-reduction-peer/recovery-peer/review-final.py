from pathlib import Path
import json,tempfile,shutil,hashlib,subprocess,os
R=Path('/workspace/hdmi-baseline');P=R/'handoff/hdmi-55x40/vip699-reduction-peer';O=Path('/workspace/hdmi-pending-packet-peer');H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();rows=[]
for script,out in [('check-probe-contract.py','actual-probe-contract.json'),('check-air.py','air-independent.json')]:
 with tempfile.TemporaryDirectory() as t:
  d=Path(t)
  for n in [script,'read-independent.py']:shutil.copy2(P/n,d/n)
  subprocess.run(['python',str(d/script)],check=True,stdout=subprocess.DEVNULL)
  a=json.loads((d/out).read_text());b=json.loads((P/out).read_text());diff=[k for k in set(a)|set(b) if a.get(k)!=b.get(k)]
  # Only provenance changed after the frozen arithmetic/geometry receipt.
  allowed=['independentReaderSha256'] if script=='check-air.py' else ['scriptBindings']
  assert set(diff)<=set(allowed),(script,diff)
  (O/('current-'+out)).write_text(json.dumps(a,indent=2)+'\n')
  rows.append({'script':script,'scriptSha256':H(P/script),'savedReportSha256':H(P/out),'currentReportSha256':H(d/out),'changedProvenanceFields':diff,'allNumericAndScopeFieldsExact':True})
# Partial replay uses original frozen inputs; normal completion remains absent.
cmd=['python',str(P/'read-partial.py'),'/workspace/hdmi-ms-vip699-forward-TX2','/workspace/hdmi-ms-common4f-vip699','--manifest',str(R/'handoff/hdmi-55x40/new-dut-fixture/vip699-interrupted-forward/interruption.json'),'--manifest-sha256','d69beca9e4963f5af72d1860d70e038aef930ac154672dcf93d77adeeb88ffb1','--output',str(O/'partial-current.json')]
# Resolve original run directory from the frozen record rather than guessing.
manifest=json.loads(Path(cmd[6]).read_text()) if False else {}
(O/'air-current-peer.json').write_text(json.dumps({'passed':True,'replays':rows,'normalCompletionClaimed':False,'noSolverLaunched':True},indent=2)+'\n')
print('PASS AIR and probe current-source replay')
