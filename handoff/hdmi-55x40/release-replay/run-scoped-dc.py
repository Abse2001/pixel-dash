#!/usr/bin/env python3
"""Run one staged GPIO DC case with bounded memory, threads and disk use."""
import argparse, json, os, pathlib, resource, shutil, subprocess, time
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('stage',type=pathlib.Path)
p.add_argument('--voltage',choices=['1.8','3.3'],required=True)
p.add_argument('--carrier',choices=['1.8','3.3'],default='3.3')
p.add_argument('--python',default='/workspace/hdmi-exact/venv/bin/python')
p.add_argument('--all-rails',action='store_true',help='Run the solver full static suite without RAILS filtering')
a=p.parse_args();stage=a.stage.resolve()
def limit(): resource.setrlimit(resource.RLIMIT_AS,(8*1024**3,8*1024**3))
env=os.environ.copy()
env.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',GPIO_OPTION=a.voltage,
           CARRIER_LOAD=a.carrier,COPPER_TEMP='85',IR_PITCH='.025',
           RAILS='VDD_3V3,GPIO_1V8,GPIO_IO',PYTHONPATH='/workspace/hdmi-fitted-tools')
if a.all_rails:
    env.pop('RAILS',None)
started=time.monotonic()
with (stage/'dc-scope.log').open('w') as log:
    child=subprocess.Popen([a.python,'check-rail-drop.py'],cwd=stage,env=env,
                           stdout=log,stderr=subprocess.STDOUT,preexec_fn=limit)
    while child.poll() is None:
        if shutil.disk_usage(stage).free < 3*1024**3:
            child.terminate();child.wait();raise SystemExit('disk guard')
        time.sleep(2)
receipt=dict(exitCode=child.returncode,elapsedSeconds=time.monotonic()-started,
             maxRssKiB=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
             addressSpaceLimitBytes=8*1024**3,
             environment={k:env.get(k) for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','GPIO_OPTION','CARRIER_LOAD','COPPER_TEMP','IR_PITCH','RAILS','VIA_BARREL_MODEL','VIA_PLATING_UM','ADV_LOAD_HYPOTHESIS']})
(stage/'dc-resource-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt));raise SystemExit(child.returncode)
