"""Sequentially reroute relocated low-speed controls in pending geometry only.

Prefer keeping the primary VIN layer available. Each route is constructed with
exact copper constraints. No active inputs or fabrication release are changed.
"""
from pathlib import Path
import os,re,subprocess,sys
R=Path(__file__).resolve().parent
for net in ('SCL0_OUT','SD_PWR_ON_OUT','NEXTRST_OUT'):
 for link in range(4):
  for avoid in ('inner3',''):
   env=dict(os.environ,ALLOW_FROZEN_OWN=net,CLEAR_ROUTABLE_PLANES='VIN_5V,VDD_1V8,VSYS',EXTRA_VIA_NET=net,EXTRA_VIA_WIDTH='.1',EXTRA_VIA_GROUPS='0,1',EXTRA_VIA_AVOID_LAYERS=avoid)
   env.pop('EXTRA_VIA_DIAGNOSTIC',None)
   log=R/'dist'/f'control-route-{net}-{link}-{avoid or "all"}.log'
   print('Routing',net,'link',link,'avoid',avoid or 'none',flush=True)
   with log.open('w') as f:
    result=subprocess.run([sys.executable,str(R/'route-with-extra-vias.py')],cwd=R,env=env,stdout=f,stderr=subprocess.STDOUT)
   output=log.read_text()
   if result.returncode==0:break
   if 'No through-via portal path' not in output:raise RuntimeError(str(log)+'\n'+output[-1500:])
  else:raise RuntimeError('No route for '+net+'; inspect '+str(log))
  match=re.search(r'remaining groups (\d+)',output)
  if not match:raise RuntimeError('Missing completion count: '+str(log))
  print(net,'remaining groups',match.group(1),flush=True)
  if int(match.group(1))==1:break
 else:raise RuntimeError('Too many repair links for '+net)
print('Relocated control nets connected in pending geometry; all release checks required.',flush=True)
