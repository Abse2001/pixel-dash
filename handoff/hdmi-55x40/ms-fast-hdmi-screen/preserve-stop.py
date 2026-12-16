import pathlib,json,hashlib,tarfile
p=pathlib.Path('/workspace/hdmi-ms-post-forward-TX2-95934-t3');r=json.loads((p/'run.json').read_text());assert r['normalRawCapture'] is False and r['guardStop']=='supervisor received signal 15' and r['exitCode']==-15
h=lambda f:hashlib.sha256(pathlib.Path(f).read_bytes()).hexdigest()
for n,v in r['filesSha256'].items():assert h(p/n)==v
out=pathlib.Path('/workspace/hdmi-si/handoff/hdmi-55x40/new-dut-fixture/post-forward-user-stop');out.mkdir(exist_ok=False)
with tarfile.open(out/'actual-intentionally-stopped-capture.tar.gz','w:gz') as t:
 for f in sorted(p.iterdir()):
  if f.is_file() and f.name!='supervisor.stdout':t.add(f,arcname=f.name)
receipt={'reason':'Explicit user-requested qualitative-screen pivot; coordinator directed graceful supervisor SIGTERM. NOT numerical/board failure. No restart.','rootAuthorizedSupervisorPid':8380,'nativePid':8381,'identityVerifiedBeforeSignal':True,'normalRawCapture':False,'nativeStepsUnknownBeyondLastLog':True,'lastLoggedStep':6923,'fullRequestedSteps':95934,'fullPulseCaptured':False,'runReceiptSha256':h(p/'run.json'),'allRunHashBoundFilesVerified':True,'archiveSha256':h(out/'actual-intentionally-stopped-capture.tar.gz'),'noRFPassFromPartial':True,'boardNativeUnchanged':True}
(out/'intentional-stop.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
