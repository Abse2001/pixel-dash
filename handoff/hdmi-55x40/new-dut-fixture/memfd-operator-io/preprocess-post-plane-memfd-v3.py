"""Detached, self-guarded no-march: anonymous XML and VTK FDs; never changes native physics."""
import pathlib,os,sys,json,hashlib,time,subprocess,resource,shutil,re,signal,stat
from xml.etree import ElementTree as E
from measurement_deck import load_deck
p=pathlib.Path(sys.argv[1]).resolve();assert not(p/'preprocess.json').exists() and not(p/'operator_dump.vtr').exists() and not(p/'operator_dump.vtr').is_symlink();entry=time.monotonic();requestedStop=None
FLOOR=2**31;HEADROOM=128*2**20;OUTPUTCAP=64*2**20;CGCAP=13*2**30;RSSCAP=4*2**30;COPYMARGIN=32*2**20
sha=lambda b:hashlib.sha256(b).hexdigest()
def atomic(name,obj):
 t=p/(name+'.tmp.'+str(os.getpid()));t.write_text(json.dumps(obj,indent=2)+'\n');os.replace(t,p/name)
def ident(pid):
 v=pathlib.Path('/proc',str(pid),'stat').read_text().rsplit(') ',1)[1].split();return {'pid':pid,'startTicks':int(v[19]),'bootId':pathlib.Path('/proc/sys/kernel/random/boot_id').read_text().strip(),'sessionId':os.getsid(pid),'affinity':sorted(os.sched_getaffinity(pid))}
def stopping(n,f):
 global requestedStop
 requestedStop='supervisor received signal '+str(n)
signal.signal(signal.SIGTERM,stopping);signal.signal(signal.SIGINT,stopping)
def free():return shutil.disk_usage('/workspace').free
def cg():return int(pathlib.Path('/sys/fs/cgroup/memory.current').read_text())
def allocated(folder):
 total=0
 for f in folder.rglob('*'):
  try:
   s=f.stat()
   if stat.S_ISREG(s.st_mode) and s.st_dev==p.stat().st_dev:total+=s.st_blocks*512
  except FileNotFoundError:pass
 return total
def fds(pid):
 out=[]
 for f in pathlib.Path('/proc',str(pid),'fd').glob('*'):
  try:
   s=f.stat()
   if stat.S_ISREG(s.st_mode):out.append({'fd':int(f.name),'target':os.readlink(f),'bytes':s.st_size,'allocatedBytes':s.st_blocks*512,'device':s.st_dev,'sameWorkspaceDevice':s.st_dev==p.stat().st_dev,'links':s.st_nlink})
  except (FileNotFoundError,PermissionError,ProcessLookupError):pass
 return out
assert free()>=FLOOR+HEADROOM and cg()<CGCAP;assert not any(f.read_text().strip().lower()=='openems' for f in pathlib.Path('/proc').glob('[0-9]*/comm') if f.exists());atomic('supervisor-identity.json',ident(os.getpid()))
r=json.loads((p/'receipt.json').read_bytes());raw=load_deck(p);assert sha(raw)==r['deckSha256']=='fdc59a67158a6f2033fdad139089816cd5e5a9b7efa13d6c6bbb81d5796f86aa';assert r['nativeSha256']=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6';fdtd=E.fromstring(re.search(rb'<FDTD\b.*?</FDTD>',raw,re.S)[0]);assert fdtd.get('NumberOfTimesteps')=='1' and float(fdtd.get('endCriteria'))==1e-100;ex=fdtd.find('Excitation');assert float(ex.get('f0'))==0 and float(ex.get('fc'))==10e9
rt=pathlib.Path('/workspace/hdmi-ms-em-runtime/root/usr');aabb=pathlib.Path('/workspace/hdmi-ms-aabb-runtime/libcsxcad_aabb_cull.so');assert sha(aabb.read_bytes())=='a10a7a8170c55dc0e4009587bf3520eb45a407eedf134228bc7db744516f011d';assert sha((rt/'bin/openEMS').read_bytes())=='1f0f69ddea3e21d1e58de6785893481cab98543ba6b55068b2b69b5e63fa4455'
assert free()>=FLOOR+HEADROOM and cg()<CGCAP
if requestedStop:atomic('preprocess.json',{'dutPreprocessCompletedWithinBudget':False,'nativeNotLaunched':True,'guardStop':requestedStop});raise SystemExit(1)
infd=os.memfd_create('HDMI-verified-XML-input');view=memoryview(raw)
while len(view):written=os.write(infd,view[:1024*1024]);assert written>0;view=view[written:]
os.lseek(infd,0,0);assert os.fstat(infd).st_size==len(raw);outfd=os.memfd_create('HDMI-operator-output-whole');link=p/'operator_dump.vtr';target='/proc/self/fd/'+str(outfd);link.symlink_to(target);tmpdir=p/'native-tmp';tmpdir.mkdir();atomic('memfd-start.json',{'inputFdDevice':os.fstat(infd).st_dev,'outputFdDevice':os.fstat(outfd).st_dev,'workspaceDevice':p.stat().st_dev,'outputFileCapBytes':OUTPUTCAP,'workspaceFloorBytes':FLOOR,'prelaunchHeadroomBytes':HEADROOM,'nativeFPRuntime':'original defaultFP +AABB only; FTZ notadopted'})
profile=[];minimumFree=free();peakRss=0;peakCg=cg();peakOutput=0;stopFree=None;guard=None;last=-10;start=time.monotonic()
with (p/'preprocess.log').open('wb') as log:
 q=subprocess.Popen([str(rt/'bin/openEMS'),'/proc/self/fd/'+str(infd),'--no-simulation','--debug-operator','--disable-dumps','--engine=multithreaded','--numThreads=3'],cwd=p,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,pass_fds=[infd,outfd],env=dict(os.environ,LD_LIBRARY_PATH=str(rt/'lib/x86_64-linux-gnu'),LD_PRELOAD=str(aabb),OMP_NUM_THREADS='3',OPENBLAS_NUM_THREADS='1',TMPDIR=str(tmpdir)),preexec_fn=lambda:resource.setrlimit(resource.RLIMIT_FSIZE,(OUTPUTCAP,OUTPUTCAP)))
 atomic('native-identity.json',ident(q.pid))
 while q.poll() is None:
  try:m=re.search(r'VmRSS:\s+(\d+)',pathlib.Path('/proc',str(q.pid),'status').read_text());rss=int(m[1])*1024 if m else 0
  except FileNotFoundError:rss=0
  available=free();memory=cg();output=os.fstat(outfd).st_size;elapsed=time.monotonic()-start;minimumFree=min(minimumFree,available);peakRss=max(peakRss,rss);peakCg=max(peakCg,memory);peakOutput=max(peakOutput,output)
  snapshot={'elapsedSeconds':elapsed,'rssBytes':rss,'cgroupMemoryBytes':memory,'workspaceFreeBytes':available,'ramOutputBytes':output,'nativeRegularFileDescriptors':fds(q.pid),'workingDirectoryAllocatedOnWorkspaceDeviceBytes':allocated(p),'privateTmpAllocatedOnWorkspaceDeviceBytes':allocated(tmpdir)}
  if elapsed-last>=5:last=elapsed;profile.append(snapshot);atomic('cpu-profile.json',profile)
  if requestedStop or available<FLOOR or rss>RSSCAP or memory>CGCAP or output>OUTPUTCAP or elapsed>900:
   guard=requestedStop or('workspace disk floor' if available<FLOOR else'child RSS' if rss>RSSCAP else'cgroup13GiB' if memory>CGCAP else'RAM output64MiB' if output>OUTPUTCAP else'900s wall');stopFree=available;atomic('guard-instant.json',snapshot);q.terminate()
   try:q.wait(timeout=3)
   except subprocess.TimeoutExpired:q.kill();q.wait(timeout=3)
   break
  time.sleep(.05)
os.close(infd);text=(p/'preprocess.log').read_text();counts=re.findall(r'AABB_CULL_UPDATE_RECEIPT supported=(\d+) fallback=(\d+)',text);keptLink=link.is_symlink() and os.readlink(link)==target;size=os.fstat(outfd).st_size;peakOutput=max(peakOutput,size);nativeOK=q.returncode in(0,1) and guard is None and 'preprocessing only' in text and 'FDTD timestep is:' in text and 'Running FDTD engine'not in text and bool(counts) and int(counts[-1][0])>0;persisted=False;outHash=None
if keptLink and size>0 and size<=OUTPUTCAP:
 os.lseek(outfd,0,0);parts=[]
 while True:
  b=os.read(outfd,1024*1024)
  if not b:break
  parts.append(b)
 data=b''.join(parts);assert len(data)==size;outHash=sha(data)
 if nativeOK and free()-size>FLOOR+COPYMARGIN:
  temp=p/'operator_dump.vtr.persist.tmp';temp.write_bytes(data);assert sha(temp.read_bytes())==outHash;os.replace(temp,link);persisted=True
 elif nativeOK:guard='insufficient post-exit copy headroom'
if link.is_symlink():link.unlink()
os.close(outfd);success=nativeOK and persisted;atomic('io-output.json',{'nativeWriterKeptMemfdSymlink':keptLink,'ramOutputBytes':size,'ramOutputSha256':outHash,'atomicallyPersistedAndReadbackVerified':persisted,'postExitCopyMarginBytes':COPYMARGIN,'workspaceFreeBytesAfterCopy':free(),'wholeOutputCapBytes':OUTPUTCAP,'noNativePhysicsChange':True});minimumFree=min(minimumFree,free());files={f.name:sha(f.read_bytes()) for f in p.iterdir() if f.is_file() and f.name!='supervisor.stdout' and '.tmp.'not in f.name};report={'launcherSha256':sha(pathlib.Path(__file__).read_bytes()),'deckSha256':r['deckSha256'],'nativeSha256':r['nativeSha256'],'solverSha256':sha((rt/'bin/openEMS').read_bytes()),'aabbShimSha256':sha(aabb.read_bytes()),'measurementRecipeSha256':sha((p/'measurement.recipe.json').read_bytes()),'measurementLoaderSha256':sha(pathlib.Path(__file__).with_name('measurement_deck.py').read_bytes()),'marchingRan':False,'dutPreprocessCompletedWithinBudget':success,'exitCode':q.returncode,'guardStop':guard,'nativeWallSeconds':time.monotonic()-start,'totalWallSeconds':time.monotonic()-entry,'peakObservedRssBytes':peakRss,'peakCgroupMemoryBytes':peakCg,'peakRamOutputBytes':peakOutput,'minimumObservedWorkspaceFreeBytes':minimumFree,'workspaceFreeBytesAtStop':stopFree,'workspaceFloorBytes':FLOOR,'prelaunchHeadroomBytes':HEADROOM,'excludedLiveOutputFromInternalHashes':['supervisor.stdout'],'aabbUpdateCounts':list(map(int,counts[-1])) if counts else None,'filesSha256':files,'scope':'Whole-board no-march operator I/O only; defaultFP/AABB, no fieldcapture/physicalqualification. AnonymousoutputRAM is budgeted separately from workspace free disk.','boardQualified':False};atomic('preprocess.json',report);print(json.dumps(report,indent=2));raise SystemExit(0 if success else 1)
