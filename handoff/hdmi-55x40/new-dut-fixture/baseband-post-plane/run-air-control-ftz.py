"""Sole-job bounded AIR operator/march; no long DUT launch."""
import pathlib,json,hashlib,subprocess,os,time,shutil,re,resource,sys
p=pathlib.Path(sys.argv[1]);mode=sys.argv[2];threads=int(sys.argv[3]) if len(sys.argv)>3 else 3;assert threads in [1,3];assert mode in ['operator','march'];report=p/(mode+'-run.json');assert not report.exists();sha=lambda b:hashlib.sha256(b).hexdigest();rt=pathlib.Path('/workspace/hdmi-ms-em-runtime/root/usr');shim=pathlib.Path('/workspace/hdmi-ms-aabb-runtime/libcsxcad_aabb_cull.so');assert sha((p/'deck.xml').read_bytes())==json.loads((p/'input.json').read_bytes())['deckSha256'];assert not any(f.read_text().strip().lower()=='openems' for f in pathlib.Path('/proc').glob('[0-9]*/comm') if f.exists());assert shutil.disk_usage(p).free>2**31+5*2**20
cmd=[str(rt/'bin/openEMS'),'deck.xml','--engine=multithreaded','--numThreads='+str(threads),'--disable-dumps']
if mode=='operator':cmd+=['--no-simulation','--debug-operator']
ftz=pathlib.Path('/workspace/hdmi-ms-waveform-review/libupstream_ftz.so');assert sha(ftz.read_bytes())=='107c5525d8e77822327cb18b6f36968824fd6bd531674cdf36bb7c925d3ec84c';start=time.monotonic();peak=0;guard=None
with (p/(mode+'.log')).open('wb') as log:
 q=subprocess.Popen(cmd,cwd=p,stdout=log,stderr=subprocess.STDOUT,env=dict(os.environ,LD_LIBRARY_PATH=str(rt/'lib/x86_64-linux-gnu'),LD_PRELOAD=str(shim)+':'+str(ftz),OMP_NUM_THREADS=str(threads),OPENBLAS_NUM_THREADS='1'),preexec_fn=lambda:resource.setrlimit(resource.RLIMIT_FSIZE,(8*2**20,8*2**20)))
 while q.poll() is None:
  try:m=re.search(r'VmRSS:\s+(\d+)',pathlib.Path('/proc',str(q.pid),'status').read_text());rss=int(m[1])*1024 if m else 0
  except FileNotFoundError:rss=0
  peak=max(peak,rss)
  if time.monotonic()-start>240 or rss>4*2**30 or shutil.disk_usage(p).free<2**31:
   guard='240s/RSS4GiB/disk2GiB guard';q.terminate();q.wait(timeout=3);break
  time.sleep(.1)
r={'mode':mode,'exit':q.returncode,'guardStop':guard,'wallSeconds':time.monotonic()-start,'peakRssBytes':peak,'threads':threads,'stepsRequested':int(re.search(rb'NumberOfTimesteps="(\d+)"',(p/'deck.xml').read_bytes())[1]),'sourceOnlyControl':True,'solverSha256':sha((rt/'bin/openEMS').read_bytes()),'shimSha256':sha(shim.read_bytes()),'ftzShimSha256':sha(ftz.read_bytes()),'runtimeChangeOnly':'upstream-intended FTZ/DAZ constructor0x8040; original libraries unmodified','files':{f.name:sha(f.read_bytes()) for f in p.iterdir() if f.is_file()},'qualified':False};report.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='files'}))
assert q.returncode==(1 if mode=='operator' else 0) and guard is None
if mode=='operator':assert (p/'operator_dump.vtr').exists() and 'FDTD timestep is:' in (p/'operator.log').read_text()
