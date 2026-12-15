"""Run repository CAM audit with a fail-closed parser adapter for exported centered R/C/O and standard symmetric stadium LR flashes."""
import sys,os,re,runpy,json
from pathlib import Path
module=Path(sys.argv[1]);sys.path.insert(0,str(module.parent/'checks'));import ddr_cam
old=ddr_cam.GerberFile.from_string;events=[]
def normalize(s):
 if '%LR' not in s:return s
 defs={int(i):(shape,args) for i,shape,args in re.findall(r'%ADD(\d+)([^,*]+),?([^*]*)\*%',s)};count=max(defs,default=9);newdefs=[];mapping={};selected=None;angle=0;out=[]
 def code(i,rotation):
  nonlocal count
  shape,args=defs[i]
  if rotation==0:return i
  if rotation==180:
   if shape not in ('R','C','O','VERTPILL','HORZPILL'):raise ValueError('Unsupported rotated aperture '+shape)
   return i
  if rotation not in (90,270) or shape not in ('R','C','O','VERTPILL','HORZPILL'):raise ValueError('Unsupported LR aperture/angle')
  if shape=='C':return i
  if (i,rotation) not in mapping:
   xy=args.split('X');assert (len(xy)==2 if shape in ('R','O') else len(xy)==4),'Unsupported aperture parameters';count+=1;mapping[(i,rotation)]=count;rotshape={'VERTPILL':'HORZPILL','HORZPILL':'VERTPILL'}.get(shape,shape);rotargs='X'.join([xy[1],xy[0],*xy[2:]]);newdefs.append(f'%ADD{count}{rotshape},{rotargs}*%')
  return mapping[(i,rotation)]
 for ln in s.splitlines():
  m=re.fullmatch(r'%LR([\d.]+)\*%',ln)
  if m:
   angle=float(m[1]);assert selected is not None;out.append(f'D{code(selected,angle)}*');events.append({'aperture':selected,'rotation':angle});continue
  m=re.fullmatch(r'D(\d+)\*',ln)
  if m and int(m[1])>=10:selected=int(m[1]);out.append(f'D{code(selected,angle)}*');continue
  if angle and re.search(r'D0[12]\*$',ln):raise ValueError('LR draws unsupported by analysis adapter')
  out.append(ln)
 # Insert analysis-only aperture declarations after the last original ADD.
 last=max(i for i,ln in enumerate(out) if ln.startswith('%ADD'));out[last+1:last+1]=newdefs
 return '\n'.join(out)+'\n'
# Analytic unit check: LR270 rotates2x1 centered rectangle to1x2. Original image bytes are never rewritten.
sample='%FSLAX36Y36*%\n%MOMM*%\n%ADD10R,2X1*%\nD10*\n%LR270*%\nX0Y0D03*\n%LR0*%\nM02*\n';norm=normalize(sample);f=old(norm);p=next(obj for obj in f.objects).to_primitives();pr=next(p);assert abs(pr.w-1)<1e-12 and abs(pr.h-2)<1e-12;events.clear()
ddr_cam.GerberFile.from_string=staticmethod(lambda data,*args,**kwargs:old(normalize(data),*args,**kwargs))
try:runpy.run_path(str(module/'audit-gerbers.py'),run_name='__main__')
finally:
 out=Path(os.environ['FAB_OUT'])/'lr-parser-adapter.json';out.write_text(json.dumps({'scope':'Analysis-only exact centered R/C/O and standard symmetric stadium flashes; original archive bytes unchanged','analytic90DegreeSwapTestPassed':True,'events':events},indent=2)+'\n')
