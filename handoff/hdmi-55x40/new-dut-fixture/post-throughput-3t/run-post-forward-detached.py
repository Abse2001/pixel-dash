"""Prepared fixed-horizon single-TX2 raw capture; requires separate coordinator authorization. No launch during preparation."""
import pathlib,sys,os,json,hashlib,time,re,signal,subprocess,resource,shutil,numpy as np
from measurement_deck import load_deck
model=pathlib.Path(sys.argv[1]).resolve();out=pathlib.Path(sys.argv[2]).resolve();admissionPath=pathlib.Path(sys.argv[3]);expectedAdmission=sys.argv[4];assert not(out/'run.json').exists() and not(out/'solver.log').exists();out.mkdir(exist_ok=True);claim=os.open(out/'supervisor.claim',os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(claim);sha=lambda b:hashlib.sha256(b).hexdigest();requested=None;FLOOR=2**31;CAP=95934;THREADS=3;WALL=int(sys.argv[5]);assert 600<=WALL<=26000

def atomic(name,obj):
 t=out/(name+'.tmp.'+str(os.getpid()));t.write_text(json.dumps(obj,indent=2)+'\n');os.replace(t,out/name)
def identity(pid):
 s=pathlib.Path('/proc',str(pid),'stat').read_text().rsplit(') ',1)[1].split();return {'pid':pid,'startTicks':int(s[19]),'bootId':pathlib.Path('/proc/sys/kernel/random/boot_id').read_text().strip(),'sessionId':os.getsid(pid),'affinity':sorted(os.sched_getaffinity(pid))}
def stop(n,f):
 global requested
 requested='supervisor received signal '+str(n)
signal.signal(signal.SIGTERM,stop);signal.signal(signal.SIGINT,stop)
free=lambda:shutil.disk_usage('/workspace').free;cg=lambda:int(pathlib.Path('/sys/fs/cgroup/memory.current').read_text());assert free()>FLOOR+32*2**20 and cg()<13*2**30;assert not any(f.read_text().strip().lower()=='openems' for f in pathlib.Path('/proc').glob('[0-9]*/comm') if f.exists());atomic('supervisor-identity.json',identity(os.getpid()))
admissionBytes=admissionPath.read_bytes();assert sha(admissionBytes)==expectedAdmission;admission=json.loads(admissionBytes);assert admission['rootAuthorizedSingleTX2RawCapture'] and admission['approvedMaximumWallSeconds']==WALL
assert admission['all8NativeArraysExact'] and admission['all13TargetTopologyAndRChecksPassed'] and admission['independentPeerAdmittedToThroughputOnly'];m=json.loads((model/'receipt.json').read_bytes());proof=json.loads((model/'pec-topology.json').read_bytes());parity=json.loads((model/'operator-parity.json').read_bytes());assert proof['topologyPassed'] and len(proof['topology'])==13 and all(v is True for v in proof['topology'].values());assert parity['fiveOperatorVectorsAndThreeCoordinatesExact'] and len(parity['arrays'])==8 and all(v['exactlyEqual'] for v in parity['arrays']);operatorSha=sha((model/'operator_dump.vtr').read_bytes());assert operatorSha==proof['operatorSha256']==parity['currentOperatorSha256']==admission['operatorSha256'];assert admission['deckSha256']==proof['deckSha256']==parity['currentDeckSha256']==m['deckSha256']=='fdc59a67158a6f2033fdad139089816cd5e5a9b7efa13d6c6bbb81d5796f86aa';assert admission['nativeSha256']==m['nativeSha256']=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6';assert len(proof['resistors'])==16 and all(v['bypassedResistorEdges']==0 and abs(v['actualOperatorPecNetworkEquivalentOhm']/50-1)<1e-6 for v in proof['resistors'])
raw=load_deck(model);assert sha(raw)==m['deckSha256'];old=b'NumberOfTimesteps="1"';new=b'NumberOfTimesteps="95934"';assert raw.count(old)==1;runraw=raw.replace(old,new,1);assert runraw.replace(new,old,1)==raw;names=[p['name']+'_'+leg+'_'+typ for p in m['sourceAndReceiverPorts'] for leg in ['P','N'] for typ in ['ut','it']]+[p['name'] for p in m['measurementProbeContracts']];assert len(names)==len(set(names))==88 and m['excitedPort']=='source_TX2'
rt=pathlib.Path('/workspace/hdmi-ms-em-runtime/root/usr');shim=pathlib.Path('/workspace/hdmi-ms-aabb-runtime/libcsxcad_aabb_cull.so');assert sha(shim.read_bytes())=='a10a7a8170c55dc0e4009587bf3520eb45a407eedf134228bc7db744516f011d';assert sha((rt/'bin/openEMS').read_bytes())=='1f0f69ddea3e21d1e58de6785893481cab98543ba6b55068b2b69b5e63fa4455';inputmeta={'nativeSha256':m['nativeSha256'],'modelDeckSha256':sha(raw),'runDeckSha256':sha(runraw),'stepsRequested':CAP,'threads':THREADS,'admissionReceiptSha256':sha(admissionBytes),'operatorSha256':operatorSha,'topologyReceiptSha256':sha((model/'pec-topology.json').read_bytes()),'parityReceiptSha256':sha((model/'operator-parity.json').read_bytes()),'sourceOnlyMutationFromAdmittedModel':'NumberOfTimesteps1→95934 only','expectedProbeFiles':names,'fieldOperatorOutputDisabled':True,'fpruntime':'original defaultFP+AABB only','performanceOnly':False,'rawDiagnosticOnly':True,'fullGaussianDeliberatelyTruncated':False,'drive':m['excitedPort'],'supportedMode':'720p60','pixelClockHz':74250000,'tmdsBitRatePerSecond':742500000,'firstNyquistHz':371250000,'primaryReportFrequenciesHz':[0,74250000,371250000,742500000],'widebandDiagnosticsHz':[1485000000,2970000000,4000000000,5000000000,8000000000,10000000000],'noUniversalAccuracyOrHDMIWaiverApplied':True,'electricalQualification':False};atomic('input.json',inputmeta);atomic('runtime.recipe.json',{'modelDirectory':str(model),'modelDeckSha256':sha(raw),'steps':CAP,'runDeckSha256':sha(runraw)})
if requested:atomic('run.json',{'normalRawCapture':False,'nativeNotLaunched':True,'guardStop':requested,'scope':'Rawcapture notlaunched'});raise SystemExit(1)
fd=os.memfd_create('HDMI-performance-input');v=memoryview(runraw)
while len(v):n=os.write(fd,v[:1024*1024]);assert n>0;v=v[n:]
os.lseek(fd,0,0);assert not any((out/name).exists() for name in names),'old expected probe file present'
if requested:
 os.close(fd);atomic('run.json',{'normalRawCapture':False,'nativeNotLaunched':True,'guardStop':requested,'scope':'Rawcapture stoppedafterinputstaging; native notlaunched'});raise SystemExit(1)
tmpdir=out/'native-tmp';tmpdir.mkdir();profile=[];minimum=free();peak=0;peakCg=cg();guard=None;start=time.monotonic();last=-10
with (out/'solver.log').open('wb') as log:
 q=subprocess.Popen([str(rt/'bin/openEMS'),'/proc/self/fd/'+str(fd),'--disable-dumps','--engine=multithreaded','--numThreads=3'],cwd=out,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,pass_fds=[fd],env=dict(os.environ,LD_LIBRARY_PATH=str(rt/'lib/x86_64-linux-gnu'),LD_PRELOAD=str(shim),OMP_NUM_THREADS='3',OPENBLAS_NUM_THREADS='1',TMPDIR=str(tmpdir)),preexec_fn=lambda:resource.setrlimit(resource.RLIMIT_FSIZE,(8*2**20,8*2**20)))
 atomic('native-identity.json',identity(q.pid))
 while q.poll() is None:
  try:s=re.search(r'VmRSS:\s+(\d+)',pathlib.Path('/proc',str(q.pid),'status').read_text());rss=int(s[1])*1024 if s else 0
  except FileNotFoundError:rss=0
  available=free();memory=cg();elapsed=time.monotonic()-start;minimum=min(minimum,available);peak=max(peak,rss);peakCg=max(peakCg,memory)
  if elapsed-last>=5:
   last=elapsed
   try:st=pathlib.Path('/proc',str(q.pid),'stat').read_text().split();cpu=(int(st[13])+int(st[14]))/os.sysconf('SC_CLK_TCK')
   except FileNotFoundError:cpu=None
   profile.append({'elapsedSeconds':elapsed,'rssBytes':rss,'workspaceFreeBytes':available,'cgroupMemoryBytes':memory,'processCpuSeconds':cpu});atomic('profile.json',profile)
  if requested or rss>4*2**30 or memory>13*2**30 or available<FLOOR or elapsed>WALL:
   guard=requested or('RSS4GiB' if rss>4*2**30 else'cgroup13GiB' if memory>13*2**30 else'workspace2GiBfloor' if available<FLOOR else str(WALL)+'s wall');atomic('guard-instant.json',{'guardStop':guard,'freeBytes':available,'rssBytes':rss,'cgroupMemoryBytes':memory});q.terminate()
   try:q.wait(timeout=3)
   except subprocess.TimeoutExpired:q.kill();q.wait(timeout=3)
   break
  time.sleep(.05)
os.close(fd);lateStop=requested if guard is None else None
if lateStop:guard=lateStop
text=(out/'solver.log').read_text();completion=re.findall(r'Time for\s+(\d+)\s+iterations with\s+([0-9.eE+]+)\s+cells\s*:\s*([0-9.eE+]+)\s*sec',text);actualSteps=int(completion[-1][0]) if completion else None;normal=q.returncode==0 and guard is None and actualSteps==CAP;probeValidationError=None;commonSupport=None;probeRows=[]
if normal:
 try:
  assert float(completion[-1][1])==6487728,'unexpected nativegrid size'
  sourceLengths=re.findall(r'Excitation signal length is:\s+(\d+)\s+timesteps',text);assert sourceLengths and int(sourceLengths[-1])==22669,'unexpected or truncated builtinGaussian'
  for name in names:
   a=np.loadtxt(out/name,comments='%');assert a.ndim==2 and a.shape[1]==2 and len(a)>=98 and np.isfinite(a).all() and np.all(np.diff(a[:,0])>0);probeRows.append({'file':name,'rows':len(a),'firstSeconds':float(a[0,0]),'lastSeconds':float(a[-1,0])})
  commonSupport=[max(v['firstSeconds'] for v in probeRows),min(v['lastSeconds'] for v in probeRows)];assert commonSupport[1]-commonSupport[0]>=1.2e-9,'minimum physical observation horizon missing'
 except Exception as e:
  probeValidationError=type(e).__name__+': '+str(e);guard='completed-native probe validation failure';normal=False
 if requested:guard=requested;normal=False
files={f.name:sha(f.read_bytes()) for f in out.iterdir() if f.is_file() and f.name!='supervisor.stdout' and '.tmp.'not in f.name};report={'scope':'One fixed95934step loadedTX2raw capture with raised/postreference observations. Actualtail/window/source/return/loadanalysisrequired; notcomplete8modeS/deembeddedchip/receiver/HDMIqualification. Historical−44.76 energyresidual remainsseparate;1e−100 iscapturecontrol, notprecisiontarget.','nativeSha256':m['nativeSha256'],'modelDeckSha256':sha(raw),'runDeckSha256':sha(runraw),'launcherSha256':sha(pathlib.Path(__file__).read_bytes()),'exitCode':q.returncode,'guardStop':guard,'postExitStopRespected':True,'actualNativeSteps':actualSteps,'stepsRequested':CAP,'threads':THREADS,'wallSeconds':time.monotonic()-start,'actualMarchSeconds':float(completion[-1][2]) if completion else None,'nativeReportedGridSize':float(completion[-1][1]) if completion else None,'normalRawCapture':normal,'probeValidationError':probeValidationError,'actualCommonProbeSupportSeconds':commonSupport,'peakRssBytes':peak,'peakCgroupMemoryBytes':peakCg,'minimumWorkspaceFreeBytes':minimum,'probeCount':len(probeRows),'probes':probeRows,'filesSha256':files,'excludedLiveSelfOutput':['supervisor.stdout'],'boardQualified':False};
if requested:
 normal=False;report['guardStop']=requested;report['normalRawCapture']=False;report['postExitStopRespected']=True
atomic('run.json',report);print(json.dumps(report,indent=2));raise SystemExit(0 if normal else 1)
