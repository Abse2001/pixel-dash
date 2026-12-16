#!/usr/bin/env python3
"""Bounded whole-board no-march setup with a hash-checked in-memory mesh recipe."""
import pathlib,json,gzip,hashlib,subprocess,os,shutil,time,resource,sys,re,signal,stat
from xml.etree import ElementTree as E
from measurement_deck import load_deck
p=pathlib.Path(sys.argv[1]).resolve();requestedStop=None
def stopping(signum,frame):
 global requestedStop
 requestedStop='supervisor received signal '+str(signum)
signal.signal(signal.SIGTERM,stopping);signal.signal(signal.SIGINT,stopping)
def atomic(name,obj):
 temp=p/(name+'.tmp.'+str(os.getpid()));temp.write_text(json.dumps(obj,indent=2)+'\n');os.replace(temp,p/name)
def identity(pid):
 stat=pathlib.Path('/proc',str(pid),'stat').read_text().rsplit(') ',1)[1].split();return {'pid':pid,'startTicks':int(stat[19]),'bootId':pathlib.Path('/proc/sys/kernel/random/boot_id').read_text().strip(),'sessionId':os.getsid(pid)}
atomic('supervisor-identity.json',identity(os.getpid()));
def fd_budget(pid):
 result=[]
 for f in pathlib.Path('/proc',str(pid),'fd').glob('*'):
  try:
   st=f.stat();target=os.readlink(f)
   if stat.S_ISREG(st.st_mode):result.append({'fd':int(f.name),'target':target,'logicalBytes':st.st_size,'allocatedBytes':st.st_blocks*512,'dev':st.st_dev,'sameFilesystemAsModel':st.st_dev==p.stat().st_dev,'links':st.st_nlink})
  except (FileNotFoundError,PermissionError,ProcessLookupError):pass
 return result
def allocated(folder):
 total=0
 for f in folder.rglob('*'):
  try:
   if f.is_file():total+=f.stat().st_blocks*512
  except FileNotFoundError:pass
 return total
rt=pathlib.Path('/workspace/hdmi-ms-em-runtime/root/usr');r=json.loads((p/'receipt.json').read_bytes());raw=load_deck(p);sha=lambda b:hashlib.sha256(b).hexdigest()
shim=pathlib.Path('/workspace/hdmi-ms-aabb-runtime/libcsxcad_aabb_cull.so');assert sha(shim.read_bytes())=='a10a7a8170c55dc0e4009587bf3520eb45a407eedf134228bc7db744516f011d';assert sha((rt/'lib/x86_64-linux-gnu/libCSXCAD.so.0').read_bytes())=='526ece6519dcc520404b72506ab0b5e8c0c003d30cbd6be058835aeef63487ed'
assert not r['emptyOperator'] and sha(raw)==r['deckSha256'];t=E.fromstring(raw);assert t.find('FDTD').get('NumberOfTimesteps')=='1' and not any('dump' in q.tag.lower() for q in t.iter())
assert r['mesh']['cells']<=8000000 and not (p/'preprocess.json').exists() and shutil.disk_usage(p).free>2**31+256*2**20
assert not any(f.read_text().strip().lower()=='openems' for f in pathlib.Path('/proc').glob('[0-9]*/comm') if f.exists())
assert sha(pathlib.Path(__file__).with_name('deck_recipe.py').read_bytes())=='6574d7d9e1a9d4d0b722a30e12c18bd687412ed6961850b654975eae3e524413'
del t
fd=os.memfd_create('verified-empty-mesh');os.write(fd,raw);os.lseek(fd,0,0);maxrss=0;cause=None;start=time.monotonic();last_profile=-10;profile=[];minFree=shutil.disk_usage(p).free;stopFree=None;tmpdir=p/'native-tmp';tmpdir.mkdir()
if requestedStop:
 atomic('preprocess.json',{'dutPreprocessCompletedWithinBudget':False,'guardStop':requestedStop,'nativeNotLaunched':True});raise SystemExit(1)
with (p/'preprocess.log').open('wb') as log:
 q=subprocess.Popen([str(rt/'bin/openEMS'),f'/proc/self/fd/{fd}','--no-simulation','--debug-operator','--disable-dumps','--engine=multithreaded','--numThreads=3'],cwd=p,pass_fds=[fd],env=dict(os.environ,LD_LIBRARY_PATH=str(rt/'lib/x86_64-linux-gnu'),OMP_NUM_THREADS='3',OPENBLAS_NUM_THREADS='1',LD_PRELOAD=str(shim),TMPDIR=str(tmpdir)),stdout=log,stderr=subprocess.STDOUT,preexec_fn=lambda:resource.setrlimit(resource.RLIMIT_FSIZE,(64*2**20,64*2**20)))
 atomic('native-identity.json',identity(q.pid))
 while q.poll() is None:
  try:
   m=re.search(r'VmRSS:\s+(\d+)',pathlib.Path('/proc',str(q.pid),'status').read_text());rss=int(m[1])*1024 if m else 0
  except FileNotFoundError:rss=0
  maxrss=max(maxrss,rss);freeNow=shutil.disk_usage(p).free;minFree=min(minFree,freeNow)
  if time.monotonic()-start-last_profile>=5:
   last_profile=time.monotonic()-start
   try:
    st=pathlib.Path('/proc',str(q.pid),'stat').read_text().split();status=pathlib.Path('/proc',str(q.pid),'status').read_text();threads=re.search(r'Threads:\s+(\d+)',status);profile.append({'elapsedSeconds':last_profile,'rssBytes':rss,'processCpuSeconds':(int(st[13])+int(st[14]))/os.sysconf('SC_CLK_TCK'),'threads':int(threads[1]) if threads else None,'freeDiskBytes':freeNow,'nativeRegularFileDescriptors':fd_budget(q.pid),'workingDirectoryAllocatedBytes':allocated(p),'privateTmpAllocatedBytes':allocated(tmpdir)});atomic('cpu-profile.json',profile)
   except FileNotFoundError:pass
  if requestedStop or rss>4096*2**20 or freeNow<2**31 or time.monotonic()-start>900:
   stopFree=freeNow;atomic('guard-instant.json',{'freeDiskBytes':freeNow,'nativeRegularFileDescriptors':fd_budget(q.pid),'workingDirectoryAllocatedBytes':allocated(p),'privateTmpAllocatedBytes':allocated(tmpdir)});cause=requestedStop or ('RSS' if rss>4096*2**20 else ('disk reserve' if freeNow<2**31 else '900s wall'));q.terminate()
   try:q.wait(timeout=3)
   except subprocess.TimeoutExpired:q.kill();q.wait(timeout=3)
   break
  time.sleep(.05)
os.close(fd);log=(p/'preprocess.log').read_text();success=q.returncode in (0,1) and 'preprocessing only' in log and 'FDTD timestep is:' in log and 'Running FDTD engine'not in log and cause is None
counts=re.findall(r'AABB_CULL_UPDATE_RECEIPT supported=(\d+) fallback=(\d+)',log);success=success and bool(counts) and int(counts[-1][0])>0 and (p/'operator_dump.vtr').exists()
files={f.name:sha(f.read_bytes()) for f in p.iterdir() if f.is_file() and f.name!='supervisor.stdout'}
report={'launcherSha256':sha(pathlib.Path(__file__).read_bytes()),'deckSha256':r['deckSha256'],'nativeSha256':r['nativeSha256'],'solverSha256':sha((rt/'bin/openEMS').read_bytes()),'aabbShimSha256':sha(shim.read_bytes()),'originalCSXCADSha256':sha((rt/'lib/x86_64-linux-gnu/libCSXCAD.so.0').read_bytes()),'measurementRecipeSha256':sha((p/'measurement.recipe.json').read_bytes()),'measurementLoaderSha256':sha(pathlib.Path(__file__).with_name('measurement_deck.py').read_bytes()),'emptyOnly':False,'marchingRan':False,'dutPreprocessCompletedWithinBudget':success,'exitCode':q.returncode,'guardStop':cause,'minimumObservedDiskFreeBytes':minFree,'diskFreeBytesAtStop':stopFree,'excludedLiveOutputFromInternalHashes':['supervisor.stdout'],'prelaunchHeadroomBytes':256*2**20,'peakObservedRssBytes':maxrss,'wallSeconds':time.monotonic()-start,'filesSha256':files,'aabbUpdateCounts':list(map(int,counts[-1])) if counts else None,'scope':'BoundedWHOLEboardgrounded8port preprocessing only. 4GiB measured-resourcebudget within16GiB VM; no fieldmarching. No field marching; completion is not source/port calibration or board qualification.'};atomic('preprocess.json',report);print(json.dumps(report,indent=2));sys.exit(0 if success else 1)
