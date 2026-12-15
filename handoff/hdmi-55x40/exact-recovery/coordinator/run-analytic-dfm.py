#!/usr/bin/env python3
"""Run one analytic DFM entry point with bounded memory and reproducibility metadata."""
import argparse,json,os,pathlib,resource,subprocess,sys,time
p=argparse.ArgumentParser(description=__doc__);p.add_argument('native');p.add_argument('module');p.add_argument('expected_sha');p.add_argument('output',type=pathlib.Path);a=p.parse_args()
cmd=[sys.executable,str(pathlib.Path(__file__).with_name('audit-native-analytic-dfm.py')),a.native,a.module,'--expected-native-sha256',a.expected_sha]
env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1');start=time.monotonic()
def limits():resource.setrlimit(resource.RLIMIT_AS,(4*2**30,4*2**30))
with a.output.open('w') as out,a.output.with_suffix('.stderr.log').open('w') as err:r=subprocess.run(cmd,stdout=out,stderr=err,env=env,preexec_fn=limits)
meta=dict(command=cmd,exitCode=r.returncode,elapsedSeconds=time.monotonic()-start,maximumRssKiB=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,addressSpaceLimitBytes=4*2**30)
a.output.with_suffix('.resource.json').write_text(json.dumps(meta,indent=2)+'\n');print(json.dumps(meta));raise SystemExit(r.returncode)
