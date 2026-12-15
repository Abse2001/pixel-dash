import sys,re,json
from pathlib import Path
import argparse
p=argparse.ArgumentParser();p.add_argument('--work-root',type=Path,required=True);root=p.parse_args().work_root;s=(root/'audit-cam-lr.py').read_text().split('# Analytic unit check:')[0];s=s.replace('module=Path(sys.argv[1])',f"module=Path({str(root/'project/source/pipeline/module')!r})");ns={};exec(compile(s,'audit-cam-lr.py','exec'),ns);normalize=ns['normalize'];old=ns['old'];results=[]
base='%FSLAX36Y36*%\n%MOMM*%\n%ADD10R,2X1*%\nD10*\n%LR270*%\nX0Y0D03*\n%LR0*%\nM02*\n';f=old(normalize(base));obj=f.objects[0];ps=list(obj.to_primitives());assert len(ps)==1 and abs(ps[0].w-1)<1e-12 and abs(ps[0].h-2)<1e-12;results.append({'test':'270degree centered rectangle swaps width/height','passed':True})
for name,text in [('unsupported45degree',base.replace('LR270','LR45')),('rotated draw instead of flash',base.replace('D03','D01'))]:
 try:normalize(text)
 except (ValueError,AssertionError):results.append({'test':name,'passed':True})
 else:raise AssertionError(name+' accepted')
expected={'HORZPILL':['21,1,$1-$3,$2,0.0,0.0,0.0*','1,1,$3,0.0-$4,0.0*','1,1,$3,$4,0.0*'],'VERTPILL':['21,1,$1,$2-$3,0.0,0.0,0.0*','1,1,$3,0.0,0.0-$4*','1,1,$3,0.0,$4*']}
for voltage in ['1.8','3.3']:
 text=(root/'checks'/('cam-'+voltage)/'gerbers/F_Paste.gbr').read_text()
 for name,lines in expected.items():
  macro=re.search('%AM'+name+r'\*(.*?)%',text,re.S)[1];actual=[x.strip() for x in macro.splitlines() if x.strip() and not x.strip().startswith('0 ')];assert actual==lines
 results.append({'test':voltage+'actual converter stadium definitions are centered symmetric standard macros','passed':True});out=normalize(text);assert '%LR' not in out;results.append({'test':voltage+'actual paste LR normalization complete','passed':True})
(root/'checks/lr-adapter-tests.json').write_text(json.dumps({'allPassed':True,'tests':results,'scope':'Analysis adapter only; no native or manufacturing archive edits'},indent=2)+'\n');print(results)
