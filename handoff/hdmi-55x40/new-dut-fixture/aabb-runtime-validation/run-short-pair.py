import pathlib,subprocess,sys,json
p=pathlib.Path(__file__).parent;done=[]
for case,mode in [('short-original','original'),('short-patched','patched'),('air-diff-patched','patched'),('air-common-patched','patched')]:
 q=subprocess.run([sys.executable,str(p/'run-control.py'),str(p/case),mode,'march'],capture_output=True,text=True);(p/(case+'.stdout')).write_text(q.stdout+q.stderr);assert q.returncode==0,(case,q.stdout,q.stderr);done.append(case);(p/'short-progress.json').write_text(json.dumps({'done':done},indent=2)+'\n')
print(json.dumps({'done':done}))
