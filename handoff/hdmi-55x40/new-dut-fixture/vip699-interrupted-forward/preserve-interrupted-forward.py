"""Preserve interrupted capture exactly; does not manufacture a completed run receipt."""
import pathlib,json,hashlib,re,datetime,subprocess,gzip,tarfile,io,numpy as np
src=pathlib.Path('/workspace/hdmi-ms-common4f-TX2-vip699-95934-t3');dst=pathlib.Path('/workspace/hdmi-si/handoff/hdmi-55x40/new-dut-fixture/vip699-interrupted-forward');dst.mkdir(exist_ok=False);sha=lambda b:hashlib.sha256(b).hexdigest();assert not(src/'run.json').exists();assert subprocess.run(['pgrep','-x','openEMS'],capture_output=True).returncode==1
files={p.name:sha(p.read_bytes()) for p in src.iterdir() if p.is_file()};log=(src/'solver.log').read_text();steps=[int(v) for v in re.findall(r'Timestep:\s+(\d+)',log)];assert steps[-1]==61318 and 'Time for 95934 iterations' not in log
rows=[]
for p in sorted(src.iterdir()):
 if p.name.endswith(('_ut','_it')):
  a=np.loadtxt(p,comments='%');rows.append({'file':p.name,'sha256':files[p.name],'rows':len(a),'firstSeconds':float(a[0,0]),'lastSeconds':float(a[-1,0]),'peakAbsoluteValue':float(max(abs(a[:,1]))),'finite':bool(np.isfinite(a).all()),'strictlyIncreasingTime':bool(np.all(np.diff(a[:,0])>0))})
assert len(rows)==32 and all(r['finite'] and r['strictlyIncreasingTime'] for r in rows)
profile=json.loads((src/'profile.json').read_bytes());receipt={'state':'INTERRUPTED_BY_ENVIRONMENT_LOSS_COMPLETION_UNVERIFIED_NOT_NORMAL_EXIT','observedAfterReconnectUtc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'requestedSteps':95934,'lastLogReportedStep':steps[-1],'actualCompletedStepsUnknown':True,'noOpenEMSProcessAfterReconnect':True,'oldPid69042Absent':True,'oldWatcher70078Absent':True,'runJsonAbsent':True,'normalCompletionLogMarkerAbsent':True,'execSessions28954And17559':'transport disconnected; recovery timed out after45s','lastSavedProfile':profile[-1],'peakSavedRssBytes':max(p['rssBytes'] for p in profile),'minimumSavedDiskFreeBytes':min(p['freeDiskBytes'] for p in profile),'rawProbeCount':len(rows),'rawProbes':rows,'partialCommonProbeSupportSeconds':[max(r['firstSeconds'] for r in rows),min(r['lastSeconds'] for r in rows)],'filesSha256':files,'completedCaptureReducersRun':False,'captureResumableFromPortTraces':False,'note':'A surviving native FDTD engine could have continued; after reconnection no process/native state survived. Port traces do not contain full E/H memory. No restart launched. This partial capture is not a95934step result or RF qualification. Existing operator/nativeR/topology proofs remain separately scoped.','boardQualified':False}
(dst/'interruption.json').write_text(json.dumps(receipt,indent=2)+'\n')
with (dst/'partial-raw.tar.gz').open('wb') as out:
 with gzip.GzipFile(fileobj=out,mode='wb',mtime=0) as gz:
  with tarfile.open(fileobj=gz,mode='w') as tar:
   for name in sorted(files):
    b=(src/name).read_bytes();i=tarfile.TarInfo(name);i.size=len(b);i.mtime=0;i.mode=0o600;tar.addfile(i,io.BytesIO(b))
with tarfile.open(dst/'partial-raw.tar.gz') as tar:
 assert {m.name:sha(tar.extractfile(m).read()) for m in tar.getmembers()}==files
(dst/'archive-verification.json').write_text(json.dumps({'archiveSha256':sha((dst/'partial-raw.tar.gz').read_bytes()),'files':len(files),'allArchivedBytesMatchInterruptedOriginals':True,'noSyntheticRunJson':True},indent=2)+'\n');print(json.dumps({'lastLogStep':steps[-1],'partialCommonSupportSeconds':receipt['partialCommonProbeSupportSeconds'],'rawProbeCount':len(rows),'archiveBytes':(dst/'partial-raw.tar.gz').stat().st_size},indent=2))
