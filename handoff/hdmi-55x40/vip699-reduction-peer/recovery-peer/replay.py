from pathlib import Path
import json,hashlib,tempfile,shutil,sys
R=Path('/workspace/hdmi-baseline');B=R/'handoff/hdmi-55x40';H=lambda b:hashlib.sha256(b).hexdigest();results=[]
for folder,filename,marker,outputs in [('original-ms-source-power-binding','check-binding.py','HERE=Path(__file__).resolve().parent',['binding-and-coupled-budget.json','actual-scale-vcores.txt']),('original-ms-inductor-review','calculate.py','p=Path(__file__).resolve().parent',['five-inductor-application.json']),('original-ms-inductor-review','check-application.py','here=Path(__file__).resolve().parent',['application-closure.json'])]:
 p=B/folder;source=(p/filename).read_text();assert source.count(marker)==1
 with tempfile.TemporaryDirectory(prefix='ms-paper-peer-') as temp:
  var=marker.split('=')[0];rewritten=source.replace(marker,var+'=Path('+repr(temp)+')');exec(compile(rewritten,str(p/filename),'exec'),{'__file__':str(p/filename)})
  checks=[]
  for name in outputs:
   a=(Path(temp)/name).read_bytes();b=(p/name).read_bytes();equal=json.loads(a)==json.loads(b) if name.endswith('.json') else a==b;assert equal,(folder,name);checks.append({'output':name,'allFieldsEqual':True,'freshSha256':H(a),'savedSha256':H(b)})
  results.append({'folder':folder,'script':filename,'scriptSha256':H((p/filename).read_bytes()),'soleOutputDirectoryRelocated':True,'outputs':checks})
# Validate all published packet digests; no primary bodies were added for PET.
for folder in ['original-ms-source-power-binding','original-ms-inductor-review','original-ms-pet-feasibility','vip699-reduction-peer']:
 p=B/folder
 for name,v in json.loads((p/'manifest.json').read_text()).items():assert H((p/name).read_bytes())==(v['sha256'] if isinstance(v,dict) else v)
(Path('/workspace/hdmi-pending-packet-peer')/'power-replay.json').write_text(json.dumps({'passed':True,'readonlySourceAndArithmeticOnly':True,'replays':results,'allFourPacketManifestsVerified':True,'newCopperSolveOrNativeFirmwareChange':False},indent=2)+'\n')
