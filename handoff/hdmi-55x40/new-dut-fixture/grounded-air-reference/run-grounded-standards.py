import pathlib,subprocess,json,sys,time
p=pathlib.Path(__file__).parent;py=sys.executable;start=time.monotonic();done=[]
for case in ['400-diff','200-diff','100-common']:
 d='/workspace/hdmi-ms-grounded-air'+case
 for script,args in [('run-grounded-coupon.py',[d,'operator']),('audit-grounded-network.py',[d]),('run-grounded-coupon.py',[d,'march'])]:
  
  if script=='run-grounded-coupon.py' and pathlib.Path(d,args[-1]+'-run.json').exists():continue
  q=subprocess.run([py,str(p/script),*args],capture_output=True,text=True);(p/('grounded-'+case+'-'+script+'.stdout')).write_text(q.stdout+q.stderr)
  assert q.returncode==0,(case,script,q.stdout,q.stderr)
 done.append(case);(p/'grounded-progress.json').write_text(json.dumps({'done':done,'elapsedSeconds':time.monotonic()-start},indent=2)+'\n')
print(json.dumps({'done':done,'elapsedSeconds':time.monotonic()-start}))
