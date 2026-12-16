"""Hash-bound 95934-step performance pilot. Not a full pulse, settling or electrical pass."""
import pathlib,json,hashlib,subprocess,os,shutil,time,resource,argparse,re,copy
from xml.etree import ElementTree as E
from manufacturing_deck import load_deck
from runtime_deck import load_deck as run_load
p=argparse.ArgumentParser();p.add_argument('model',type=pathlib.Path);p.add_argument('out',type=pathlib.Path);p.add_argument('--threads',type=int,choices=[3,4],default=3);a=p.parse_args();sha=lambda b:hashlib.sha256(b).hexdigest();r=json.loads((a.model/'receipt.json').read_bytes());proof=json.loads((a.model/'pec-topology.json').read_bytes());assert proof['topologyPassed'] and proof['deckSha256']==r['deckSha256'];assert len(proof['resistors'])==16 and all(v['bypassedResistorEdges']==0 and abs(v['actualOperatorPecNetworkEquivalentOhm']/50-1)<1e-6 for v in proof['resistors']);raw=load_deck(a.model);assert sha(raw)==r['deckSha256'];t=E.fromstring(raw);assert not any('dump' in v.tag.lower() for v in t.iter()) and t.find('FDTD').get('NumberOfTimesteps')=='1' and float(t.find('FDTD').get('endCriteria'))==1e-100;del t
old=b'NumberOfTimesteps="1"';new=b'NumberOfTimesteps="95934"';assert raw.count(old)==1;pilot=raw.replace(old,new,1);assert pilot.replace(new,old,1)==raw
assert not a.out.exists() and shutil.disk_usage(a.out.parent).free>2**31+20*2**20;assert not any(f.read_text().strip().lower()=='openems' for f in pathlib.Path('/proc').glob('[0-9]*/comm') if f.exists());a.out.mkdir();recipe={'modelDirectory':str(a.model),'modelDeckSha256':sha(raw),'steps':95934,'deckSha256':sha(pilot)};(a.out/'runtime.recipe.json').write_text(json.dumps(recipe,indent=2)+'\n');assert run_load(a.out)==pilot
(a.out/'input.json').write_text(json.dumps({'nativeSha256':r['nativeSha256'],'modelDeckSha256':r['deckSha256'],'runDeckSha256':sha(pilot),'modelTopologyProofSha256':sha((a.model/'pec-topology.json').read_bytes()),'steps':95934,'endCriteriaSentinel':1e-100,'onlyPhysicalInputChangeIsExplicitTimeCap':True,'scope':'One TX2 forward raw passive diagnostic with all8 differential/common port references. Fixed horizon95934steps targets common probe support1.2ns; no HDMIqualification.'},indent=2)+'\n');rt=pathlib.Path('/workspace/hdmi-ms-em-runtime/root/usr');shim=pathlib.Path('/workspace/hdmi-ms-aabb-runtime/libcsxcad_aabb_cull.so');assert sha(shim.read_bytes())=='a10a7a8170c55dc0e4009587bf3520eb45a407eedf134228bc7db744516f011d';fd=os.memfd_create('verified-common-performance');os.write(fd,pilot);os.lseek(fd,0,0);start=time.monotonic();peak=0;last=-10;profile=[];stop=None
with (a.out/'solver.log').open('wb') as log:
 q=subprocess.Popen([str(rt/'bin/openEMS'),f'/proc/self/fd/{fd}','--disable-dumps','--engine=multithreaded','--numThreads='+str(a.threads)],cwd=a.out,pass_fds=[fd],env=dict(os.environ,LD_LIBRARY_PATH=str(rt/'lib/x86_64-linux-gnu'),LD_PRELOAD=str(shim),OMP_NUM_THREADS=str(a.threads),OPENBLAS_NUM_THREADS='1'),stdout=log,stderr=subprocess.STDOUT,preexec_fn=lambda:resource.setrlimit(resource.RLIMIT_FSIZE,(8*2**20,8*2**20)))
 while q.poll() is None:
  try:m=re.search(r'VmRSS:\s+(\d+)',pathlib.Path('/proc',str(q.pid),'status').read_text());rss=int(m[1])*1024 if m else 0
  except FileNotFoundError:rss=0
  peak=max(peak,rss);elapsed=time.monotonic()-start;free=shutil.disk_usage(a.out).free
  if elapsed-last>=5:
   last=elapsed
   try:st=pathlib.Path('/proc',str(q.pid),'stat').read_text().split();profile.append({'elapsedSeconds':elapsed,'rssBytes':rss,'cpuSeconds':(int(st[13])+int(st[14]))/os.sysconf('SC_CLK_TCK'),'freeDiskBytes':free});(a.out/'profile.json').write_text(json.dumps(profile,indent=2)+'\n')
   except FileNotFoundError:pass
  if rss>4*2**30 or free<2**31 or elapsed>13000:
   stop='RSS' if rss>4*2**30 else 'disk' if free<2**31 else '13000s wall';(a.out/'ABORT').touch()
   try:q.wait(timeout=3)
   except subprocess.TimeoutExpired:q.terminate();q.wait(timeout=3)
   break
  time.sleep(.1)
os.close(fd);report={'nativeSha256':r['nativeSha256'],'modelDeckSha256':r['deckSha256'],'runDeckSha256':sha(pilot),'launcherSha256':sha(pathlib.Path(__file__).read_bytes()),'loaderSha256':sha(pathlib.Path(__file__).with_name('deck_recipe.py').read_bytes()),'solverSha256':sha((rt/'bin/openEMS').read_bytes()),'shimSha256':sha(shim.read_bytes()),'steps':95934,'threads':a.threads,'cpuQuota':pathlib.Path('/sys/fs/cgroup/cpu.max').read_text().strip(),'exitCode':q.returncode,'guardStop':stop,'wallSeconds':time.monotonic()-start,'peakRssBytes':peak,'filesSha256':{f.name:sha(f.read_bytes()) for f in a.out.iterdir() if f.is_file()},'scope':'Conditional699VIP/328open raw forward capture. All8ports2x50reference, PEC/lossless nominal stack, virtualEPreturn. AIRerrorboxes NOTtransferred, noDUTdeembedding/driver/sink/cable/complianceclaim. Acceptedhistorical-44.76energyresidual remainsseparate. EndCriteria1e-100isno-earlystop sentinel, not precisiontarget.','electricalQualified':False};(a.out/'run.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
