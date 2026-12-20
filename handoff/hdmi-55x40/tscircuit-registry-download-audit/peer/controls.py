from pathlib import Path
import zipfile,subprocess,json,csv,io,hashlib
P=Path(__file__).parent;py='/workspace/hdmi-exact/venv/bin/python';base=P/'self-fixture.zip';tmp=P/'control.zip';rows=[]
if not base.exists():
 b=Path('/workspace/hdmi-baseline/handoff/hdmi-55x40/prototype-order/single-board')
 with zipfile.ZipFile(b/'MS7210-CM4-55x40-gerbers.zip')as source,zipfile.ZipFile(base,'w',compression=zipfile.ZIP_DEFLATED)as out:
  for n in source.namelist():out.writestr('gerber/'+n,source.read(n))
  for n in ['BOM.csv','CPL.csv']:out.writestr(n,(b/n).read_bytes())
def csvmut(data,col,value,ref):
 rr=list(csv.DictReader(io.StringIO(data.decode())));fields=list(rr[0]);row=next(r for r in rr if ref in r['Designator'].split(','));row[col]=value;out=io.StringIO();w=csv.DictWriter(out,fieldnames=fields);w.writeheader();w.writerows(rr);return out.getvalue().encode()
for name,wanted in [('same',True),('edge-header-comment',True),('wrong-cpu-rotation',False),('wrong-pmic-carrier-code',False),('missing-inner-copper',False)]:
 with zipfile.ZipFile(base)as src,zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_DEFLATED)as dst:
  for n in src.namelist():
   if name=='missing-inner-copper'and n=='gerber/In1_Cu.gbr':continue
   b=src.read(n)
   if name=='edge-header-comment'and n=='gerber/Edge_Cuts.gbr':b=b'G04 HEADER ONLY CONTROL*\n'+b
   if name=='wrong-cpu-rotation'and n=='CPL.csv':b=csvmut(b,'Rotation','90','U1')
   if name=='wrong-pmic-carrier-code'and n=='BOM.csv':b=csvmut(b,'LCSC Part #','C702315','U_PMIC')
   dst.writestr(n,b)
 out=P/(name+'.json');q=subprocess.run([py,str(P/'verify.py'),str(tmp),'--out',str(out)],capture_output=True,text=True);r=json.load(open(out));assert r['passed']==wanted,(name,q.stdout,q.stderr,r);rows.append({'name':name,'expectedPass':wanted,'actualPass':r['passed'],'receiptSha256':hashlib.sha256(out.read_bytes()).hexdigest()})
tmp.unlink();base.unlink();(P/'controls.json').write_text(json.dumps({'allPassed':True,'controls':rows},indent=2)+'\n');print(rows)
