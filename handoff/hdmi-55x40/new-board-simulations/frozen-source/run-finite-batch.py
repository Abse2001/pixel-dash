import subprocess,pathlib,os,time,json,shutil
p=pathlib.Path(__file__).parent;start=time.monotonic();results=[]
for corner in ['typ','weak_heavy','strong_light']:
 for lane in ['TX0','TX1','TX2','CLK']:
  if corner=='typ' and lane=='TX0':continue
  assert time.monotonic()-start<900 and shutil.disk_usage(p).free>2**30
  assert sum(f.stat().st_size for f in p.rglob('*') if f.is_file())<64*2**20
  with (p/(lane+'-'+corner+'.log')).open('wb') as log:
   q=subprocess.run(['/workspace/hdmi-exact/venv/bin/python',str(p/'run-hdmi.py'),'--lane',lane,'--corner',corner],stdout=log,stderr=subprocess.STDOUT,timeout=min(300,900-(time.monotonic()-start)),env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1'))
  results.append({'lane':lane,'corner':corner,'exit':q.returncode});(p/'batch-progress.json').write_text(json.dumps(results,indent=2)+'\n');assert q.returncode==0
(p/'batch-complete.json').write_text(json.dumps({'wallSeconds':time.monotonic()-start,'runs':results,'scope':'Finite12scenario engineering screen; reference mask comparison only, notdeviceguarantee/compliance.'},indent=2)+'\n')
