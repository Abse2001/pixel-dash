"""Tiny native VTK writer seekable-memfd control; same operator, no field march."""
import pathlib,os,subprocess,json,hashlib,time,resource,shutil,stat
p=pathlib.Path('/workspace/hdmi-ms-air-vtk-memfd');assert not p.exists();assert shutil.disk_usage('/workspace').free>2**31;p.mkdir();parent=pathlib.Path('/workspace/hdmi-ms-baseband-air/100-diff-post40k-t1');shutil.copy2(parent/'deck.xml',p/'deck.xml');shutil.copy2(parent/'input.json',p/'input.json');assert not any(f.read_text().strip().lower()=='openems' for f in pathlib.Path('/proc').glob('[0-9]*/comm') if f.exists());rt=pathlib.Path('/workspace/hdmi-ms-em-runtime/root/usr');fd=os.memfd_create('HDMI-operator-output-tiny');target='/proc/self/fd/'+str(fd);link=p/'operator_dump.vtr';link.symlink_to(target);st=os.fstat(fd);start=time.monotonic();samples=[]
with (p/'native.log').open('wb') as log:
 q=subprocess.Popen([str(rt/'bin/openEMS'),'deck.xml','--no-simulation','--debug-operator','--disable-dumps','--engine=multithreaded','--numThreads=1'],cwd=p,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,pass_fds=[fd],env=dict(os.environ,LD_LIBRARY_PATH=str(rt/'lib/x86_64-linux-gnu'),LD_PRELOAD='/workspace/hdmi-ms-aabb-runtime/libcsxcad_aabb_cull.so',OMP_NUM_THREADS='1'),preexec_fn=lambda:resource.setrlimit(resource.RLIMIT_FSIZE,(64*2**20,64*2**20)))
 while q.poll() is None:
  samples.append({'seconds':time.monotonic()-start,'workspaceFreeBytes':shutil.disk_usage('/workspace').free,'ramOutputBytes':os.fstat(fd).st_size,'cgroupMemoryBytes':int(pathlib.Path('/sys/fs/cgroup/memory.current').read_text())})
  if time.monotonic()-start>30 or samples[-1]['workspaceFreeBytes']<2**31 or os.fstat(fd).st_size>64*2**20:q.terminate();q.wait(timeout=3);raise RuntimeError('tinyguard')
  time.sleep(.005)
assert q.returncode==1 and link.is_symlink() and os.readlink(link)==target,'writer replaced or rejected memfd symlink';size=os.fstat(fd).st_size;assert 0<size<64*2**20;os.lseek(fd,0,0);chunks=[]
while True:
 b=os.read(fd,1024*1024)
 if not b:break
 chunks.append(b)
raw=b''.join(chunks);assert len(raw)==size and shutil.disk_usage('/workspace').free-size>2**31;tmp=p/'operator_dump.vtr.persist.tmp';tmp.write_bytes(raw);sha=lambda b:hashlib.sha256(b).hexdigest();assert sha(tmp.read_bytes())==sha(raw);os.replace(tmp,link);assert not link.is_symlink() and link.read_bytes()==raw;os.close(fd)
r={'scope':'Tiny nativeAIR no-march output-location control only, notwholemodel peak/probe/physicsqualification.','nativeExitCode':q.returncode,'nativeWriterUsedSeekableInheritedMemfd':True,'writerDidNotUnlinkOrReplaceSymlink':True,'ramOutputBytes':size,'persistedOperatorSha256':sha(raw),'atomicCopyReadbackByteEqual':True,'outputMemfdDevice':st.st_dev,'workspaceDevice':p.stat().st_dev,'workspaceFloorBytes':2**31,'minimumWorkspaceFreeBytes':min(s['workspaceFreeBytes'] for s in samples),'peakCgroupMemoryBytes':max(s['cgroupMemoryBytes'] for s in samples),'wallSeconds':time.monotonic()-start,'samples':samples,'normalFieldMarchingRan':False};(p/'memfd-output-proof.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps({k:v for k,v in r.items() if k!='samples'},indent=2))
