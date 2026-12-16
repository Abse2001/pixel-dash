#!/usr/bin/env python3
"""Read-only safety/provenance snapshot; never launches/controls a process or loads XML."""
from pathlib import Path
import ast,json,hashlib,os,datetime
h=Path(__file__).resolve().parent;src=Path('/workspace/hdmi-ms-dut-fixture/preprocess-post-plane-memfd-v3.py');p=Path('/workspace/hdmi-ms-common4f-post-plane-memfd-v3');sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();assert sha(src)=='18f45f67942b6e07f93a4054061aba97a043fd1481d9501188c4fa80da560d5c';s=src.read_text();tree=ast.parse(s)
constants={}
for stmt in tree.body:
 if isinstance(stmt,ast.Assign):
  for target in stmt.targets:
   if isinstance(target,ast.Name)and target.id in ['FLOOR','HEADROOM','OUTPUTCAP','CGCAP','RSSCAP','COPYMARGIN']:constants[target.id]=eval(compile(ast.Expression(stmt.value),'const','eval'),{'__builtins__':{}})
assert constants=={'FLOOR':2**31,'HEADROOM':128*2**20,'OUTPUTCAP':64*2**20,'CGCAP':13*2**30,'RSSCAP':4*2**30,'COPYMARGIN':32*2**20}
assert "LD_PRELOAD=str(aabb)"in s and "free()-size>FLOOR+COPYMARGIN"in s and "f.name!='supervisor.stdout'"in s and "os.replace(temp,link)"in s and "assert sha(temp.read_bytes())==outHash"in s
assert "q.returncode in(0,1)"in s and "'Running FDTD engine'not in text"in s and "--no-simulation"in s and "endCriteria"in s
identities=[]
for n in ['supervisor-identity.json','native-identity.json']:
 f=p/n;r=json.loads(f.read_text());observed=dict(recorded=r,identityFileSha256=sha(f))
 try:
  actual=Path('/proc',str(r['pid']),'stat').read_text().rsplit(') ',1)[1].split();boot=Path('/proc/sys/kernel/random/boot_id').read_text().strip();observed.update(liveIdentityMatches=int(actual[19])==r['startTicks']and boot==r['bootId']and os.getsid(r['pid'])==r['sessionId'],livePpid=int(actual[1]),actualCommand=[x.decode()for x in Path('/proc',str(r['pid']),'cmdline').read_bytes().split(b'\0')if x])
 except FileNotFoundError:observed['processAlreadyExitedAtRead']=True
 identities.append(observed)
start=json.loads((p/'memfd-start.json').read_text());assert start['inputFdDevice']==start['outputFdDevice']and start['outputFdDevice']!=start['workspaceDevice'];profile=json.loads((p/'cpu-profile.json').read_text());tiny=Path('/workspace/hdmi-ms-air-vtk-memfd/memfd-output-proof.json');t=json.loads(tiny.read_text());assert t['nativeWriterUsedSeekableInheritedMemfd']and t['atomicCopyReadbackByteEqual']and t['ramOutputBytes']==269567
par=Path('/workspace/hdmi-ms-air-vtk-memfd/operator-parity.json');assert json.loads(par.read_text())['all5VectorAnd3CoordinateArraysExactlyEqual']
old=Path('/workspace/hdmi-ms-common4f-post-plane-baseband/preprocess.json');oldr=json.loads(old.read_text());assert oldr['dutPreprocessCompletedWithinBudget']is False and oldr['guardStop']=='disk reserve';n='supervisor.stdout';oldstdout=old.parent/n
live_native=[]
for c in Path('/proc').glob('[0-9]*/comm'):
 try:
  if c.read_text().strip().lower()=='openems':live_native.append(int(c.parent.name))
 except(FileNotFoundError,PermissionError):pass
result=dict(observedOpenEmsPids=live_native,atMostOneOpenEmsObserved=len(live_native)<=1,scope='Read-only lifecycle/safety snapshot duringactivev3; notwriterfailure claim, notnativeoperatoradmission orqualification.',observedUtc=datetime.datetime.now(datetime.timezone.utc).isoformat(),runnerSha256=sha(src),runnerFrozenAndUnmodified=True,guardConstantsBytes=constants,identities=identities,memfdStart=start,latestAtomicProfileSnapshot=profile[-1],finalReceiptPresentAtRead=(p/'preprocess.json').exists(),tinyControlSha256=sha(tiny),tinyAll8ParityReceiptSha256=sha(par),detachDemoSha256=sha(Path('/workspace/hdmi-ms-dut-fixture/detach-demo.json')),diskVsRamAccounting='FDdev1 isanonymousRAM, workspace27separatelyguarded; parentcopyonlyafterchildexit/free−outputsize>2GiB+32MiB;64MiB RLIMITisfilecap, notworkspacequotanorRAMtotal.',receiptHashLifecycle='supervisor.stdout excluded; profile/log/IOfilesfinalizedbeforehashlist; preprocess.jsoncreatedafterlist, so no self-reference; ownstdoutprintoccurslaterandisexcluded.',requiredIndependentAdmission='All5vectors+3coordinates decoded/equal and13topology/R checks required separately; nativeOKstage isprovisionalonly.',futureFindings=[dict(id='writer-completeness',condition='HandledVTKwriteerror couldleavepartial<=64MiB file withacceptedexit1/logmarkers; v3doesnotdecodethestream.',status='Potentialreceiptgap, NOTobservedfailure',resolution='Futureseparaterunner mustrejectVTKerrors/incompleteoutput orrequireexplicitindependentall8decode/topologycompletiongate beforeadmission.'),dict(id='late-stop',condition='requestedStop checkedbeforelaunch/inloop; signalafterchildexitnotrecheckedbeforecopy/nativeOK/finalsuccess.',status='Potentialreceiptgap, NOTobservedsignal',resolution='Futureseparateversion checkrequestedStop postexit/prepersist/prefinalsuccess; do noteditliverunner.')],previousFailure=dict(receiptSha256=sha(old),success=False,guardStop=oldr['guardStop'],recordedMutableStdoutHash=oldr['filesSha256'][n],actualStdoutHash=sha(oldstdout),reason='Oldreceipt hashedstdoutbeforeprintingitself; mismatchpreservedasadynamic-outputprovenancefinding,notrepairedhistorically.'),noNewSolverNoSignalsNoXmlRebuild=True,boardQualified=False)
(h/'peer.json').write_text(json.dumps(result,indent=2)+'\n');print('PASS read-only v3identity/device/guardreview;2futurecaveats/mandatoryindependentoutputgate preserved')
