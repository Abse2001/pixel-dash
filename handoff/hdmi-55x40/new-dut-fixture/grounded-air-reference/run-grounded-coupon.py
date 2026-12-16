import pathlib,sys,json,hashlib,subprocess,os,time,shutil,re
p=pathlib.Path(sys.argv[1]);mode=sys.argv[2];assert mode in ['operator','march'];report=p/(mode+'-run.json');assert not report.exists();rt=pathlib.Path('/workspace/hdmi-ms-em-runtime/root/usr');reserve=2**31
assert shutil.disk_usage(p).free>reserve
assert not any(f.read_text().strip().lower()=='openems' for f in pathlib.Path('/proc').glob('[0-9]*/comm') if f.exists())
assert hashlib.sha256((p/'deck.xml').read_bytes()).hexdigest()==json.loads((p/'input.json').read_text())['deckSha256']
cmd=[str(rt/'bin/openEMS'),'deck.xml','--engine=multithreaded','--numThreads=1']
if mode=='operator':cmd+=['--no-simulation','--debug-operator','--disable-dumps']
start=time.monotonic();peak=0;stop=None
with (p/(mode+'.log')).open('wb') as log:
 q=subprocess.Popen(cmd,cwd=p,env=dict(os.environ,LD_LIBRARY_PATH=str(rt/'lib/x86_64-linux-gnu'),OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1'),stdout=log,stderr=subprocess.STDOUT)
 while q.poll() is None:
  try:
   m=re.search(r'VmRSS:\s+(\d+)',pathlib.Path('/proc',str(q.pid),'status').read_text());rss=int(m[1])*1024 if m else 0
  except FileNotFoundError:rss=0
  peak=max(peak,rss)
  if shutil.disk_usage(p).free<reserve or time.monotonic()-start>600 or rss>2**31:
   stop='resource guard';q.terminate();q.wait(timeout=3);break
  time.sleep(.1)
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
r={'exit':q.returncode,'guardStop':stop,'mode':mode,'wallSeconds':time.monotonic()-start,'peakRssBytes':peak,'reserveBytes':reserve,'threads':1,'files':{f.name:sha(f) for f in p.iterdir() if f.is_file()}};report.write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
