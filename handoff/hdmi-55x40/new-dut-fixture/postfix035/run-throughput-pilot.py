#!/usr/bin/env python3
"""Bounded early-time CPU/RSS pilot, NOT electrical qualification or full transient."""
import pathlib,json,gzip,hashlib,subprocess,os,shutil,time,resource,argparse,re
from xml.etree import ElementTree as E
p=argparse.ArgumentParser();p.add_argument('model',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);p.add_argument('--expected-native-sha256',required=True);p.add_argument('--threads',type=int,choices=[1,2,4],default=4);p.add_argument('--steps',type=int,default=1000);a=p.parse_args();assert 100<=a.steps<=1000;sha=lambda b:hashlib.sha256(b).hexdigest();r=json.loads((a.model/'receipt.json').read_bytes());assert r['nativeSha256']==a.expected_native_sha256 and not r['emptyOperator'];raw=gzip.decompress((a.model/'deck.xml.gz').read_bytes());assert sha(raw)==r['deckSha256'];t=E.fromstring(raw);assert E.tostring(t)==raw and not any('dump' in q.tag.lower() for q in t.iter());fd=t.find('FDTD');old=fd.get('NumberOfTimesteps');fd.set('NumberOfTimesteps',str(a.steps));pilot=E.tostring(t);fd.set('NumberOfTimesteps',old);assert E.tostring(t)==raw
assert not a.output.exists() and shutil.disk_usage(a.output.parent).free>2**31+150*2**20;assert not any(f.read_text().strip().lower()=='openems' for f in pathlib.Path('/proc').glob('[0-9]*/comm') if f.exists());a.output.mkdir();(a.output/'deck.xml.gz').write_bytes(gzip.compress(pilot,mtime=0));rt=pathlib.Path('/workspace/hdmi-ms-em-runtime/root/usr');descriptor=os.memfd_create('verified-performance-deck');os.write(descriptor,pilot);os.lseek(descriptor,0,0);start=time.monotonic();maxrss=0;last=-10;profile=[];cause=None
with (a.output/'solver.log').open('wb') as log:
 q=subprocess.Popen([str(rt/'bin/openEMS'),f'/proc/self/fd/{descriptor}','--disable-dumps','--engine=multithreaded','--numThreads='+str(a.threads)],cwd=a.output,pass_fds=[descriptor],env=dict(os.environ,LD_LIBRARY_PATH=str(rt/'lib/x86_64-linux-gnu'),OMP_NUM_THREADS=str(a.threads),OPENBLAS_NUM_THREADS='1'),stdout=log,stderr=subprocess.STDOUT,preexec_fn=lambda:resource.setrlimit(resource.RLIMIT_FSIZE,(8*2**20,8*2**20)))
 while q.poll() is None:
  try:status=pathlib.Path('/proc',str(q.pid),'status').read_text();m=re.search(r'VmRSS:\s+(\d+)',status);rss=int(m[1])*1024 if m else 0
  except FileNotFoundError:rss=0
  maxrss=max(maxrss,rss);elapsed=time.monotonic()-start;free=shutil.disk_usage(a.output).free
  if elapsed-last>=5:
   last=elapsed
   try:
    st=pathlib.Path('/proc',str(q.pid),'stat').read_text().split();profile.append({'elapsedSeconds':elapsed,'rssBytes':rss,'cpuSeconds':(int(st[13])+int(st[14]))/os.sysconf('SC_CLK_TCK'),'freeDiskBytes':free});(a.output/'profile.json').write_text(json.dumps(profile,indent=2)+'\n')
   except FileNotFoundError:pass
  if rss>2**31 or free<2**31 or elapsed>600:
   cause='RSS' if rss>2**31 else ('disk' if free<2**31 else '600s wall');(a.output/'ABORT').touch()
   try:q.wait(timeout=3)
   except subprocess.TimeoutExpired:q.terminate();q.wait(timeout=3)
   break
  time.sleep(.1)
os.close(descriptor);files={f.name:sha(f.read_bytes()) for f in a.output.iterdir() if f.is_file()};report={'nativeSha256':r['nativeSha256'],'parentDeckSha256':r['deckSha256'],'pilotDeckSha256':sha(pilot),'launcherSha256':sha(pathlib.Path(__file__).read_bytes()),'steps':a.steps,'threads':a.threads,'cpuQuota':pathlib.Path('/sys/fs/cgroup/cpu.max').read_text().strip(),'exitCode':q.returncode,'guardStop':cause,'wallSeconds':time.monotonic()-start,'peakRssBytes':maxrss,'filesSha256':files,'scope':'Early-time performance pilot, Gaussian truncated by100–1000stepcap; NOT full source excitation/receiver settling, electrical result or calibrated HDMI qualification.','electricalQualified':False};(a.output/'run.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
