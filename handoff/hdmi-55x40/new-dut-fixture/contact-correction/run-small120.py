#!/usr/bin/env python3
import pathlib,subprocess,os,time,shutil,hashlib,json,sys,signal
from xml.etree import ElementTree as ET
p=pathlib.Path(sys.argv[1]).resolve();r=pathlib.Path('/workspace/hdmi-ms-em-runtime/root/usr');reserve=2**31
assert shutil.disk_usage(p).free>reserve,'2GiB reserve'
assert not (p/'run.json').exists() and not (p/'solver.log').exists()
tree=ET.fromstring((p/'deck.xml').read_bytes());assert not any('dump' in q.tag.lower() for q in tree.iter()),'port-only: field dumps forbidden'
m=json.loads((p/'input.json').read_bytes());assert hashlib.sha256((p/'deck.xml').read_bytes()).hexdigest()==m['deckSha256']
assert not any(f.read_text().strip().lower()=='openems' for f in pathlib.Path('/proc').glob('[0-9]*/comm') if f.exists())
start=time.monotonic();stop=None
with (p/'solver.log').open('wb') as log:
 proc=subprocess.Popen([str(r/'bin/openEMS'),'deck.xml','--engine=multithreaded','--numThreads=1'],cwd=p,env=dict(os.environ,LD_LIBRARY_PATH=str(r/'lib/x86_64-linux-gnu'),OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1'),stdout=log,stderr=subprocess.STDOUT)
 while proc.poll() is None:
  size=sum(f.stat().st_size for f in p.iterdir() if f.is_file())
  if shutil.disk_usage(p).free<reserve or size>8*2**20 or time.monotonic()-start>120:
   stop='disk-reserve' if shutil.disk_usage(p).free<reserve else 'output-or-wall-guard';(p/'ABORT').touch()
   try:proc.wait(timeout=2)
   except subprocess.TimeoutExpired:proc.terminate();proc.wait(timeout=2)
   break
  time.sleep(.1)
files={f.name:{'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()} for f in p.iterdir() if f.is_file()}
(p/'run.json').write_text(json.dumps({'exit':proc.returncode,'stopCause':stop,'wallSeconds':time.monotonic()-start,'minimumReserveBytes':reserve,'threads':1,'nativeFieldStateResumed':False,'files':files},indent=2)+'\n')
print((p/'run.json').read_text())
