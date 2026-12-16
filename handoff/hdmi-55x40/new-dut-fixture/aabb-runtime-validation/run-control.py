"""Single-slot bounded native comparison runner; no implicit board launch."""
import pathlib,os,sys,time,json,hashlib,subprocess,re,shutil
p=pathlib.Path(sys.argv[1]);mode=sys.argv[2];march=len(sys.argv)>3 and sys.argv[3]=='march';assert mode in ['original','patched'];assert not(p/'run.json').exists();rt=pathlib.Path('/workspace/hdmi-ms-em-runtime/root/usr');shim=pathlib.Path('/workspace/hdmi-ms-aabb-runtime/libcsxcad_aabb_cull.so');reserve=2**31;sha=lambda b:hashlib.sha256(b).hexdigest();assert shutil.disk_usage(p).free>reserve
assert sha((p/'deck.xml').read_bytes())==json.loads((p/'input.json').read_text())['deckSha256'];assert not any(f.read_text().strip().lower()=='openems' for f in pathlib.Path('/proc').glob('[0-9]*/comm') if f.exists())
env=dict(os.environ,LD_LIBRARY_PATH=str(rt/'lib/x86_64-linux-gnu'),OMP_NUM_THREADS='3',OPENBLAS_NUM_THREADS='1');env.pop('LD_PRELOAD',None)
if mode=='patched':env['LD_PRELOAD']=str(shim)
cmd=[str(rt/'bin/openEMS'),'deck.xml','--debug-operator','--disable-dumps','--engine=multithreaded','--numThreads=3']
if not march:cmd.append('--no-simulation')
start=time.monotonic();peak=0;stop=None
with (p/'solver.log').open('wb') as log:
 q=subprocess.Popen(cmd,cwd=p,env=env,stdout=log,stderr=subprocess.STDOUT)
 while q.poll() is None:
  try:m=re.search(r'VmRSS:\s+(\d+)',pathlib.Path('/proc',str(q.pid),'status').read_text());rss=int(m[1])*1024 if m else 0
  except FileNotFoundError:rss=0
  peak=max(peak,rss)
  if shutil.disk_usage(p).free<reserve or time.monotonic()-start>120 or rss>2**30:
   stop='resource guard';q.terminate();q.wait(timeout=3);break
  time.sleep(.05)
log=(p/'solver.log').read_text();success=stop is None and(p/'operator_dump.vtr').exists() and 'FDTD timestep is:' in log and ('Running FDTD engine' in log)==march and(q.returncode==0 if march else q.returncode in[0,1]);r={'mode':mode,'marchingRan':march,'exit':q.returncode,'success':success,'guardStop':stop,'wallSeconds':time.monotonic()-start,'peakRssBytes':peak,'threads':3,'solverSha256':sha((rt/'bin/openEMS').read_bytes()),'originalCSXCADSha256':sha((rt/'lib/x86_64-linux-gnu/libCSXCAD.so.0').read_bytes()),'preloadSha256':sha(shim.read_bytes()) if mode=='patched' else None,'launcherSha256':sha(pathlib.Path(__file__).read_bytes()),'files':{f.name:sha(f.read_bytes()) for f in p.iterdir() if f.is_file()}};(p/'run.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2));sys.exit(0 if success else 1)
