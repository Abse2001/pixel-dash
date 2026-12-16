#!/usr/bin/env python3
"""Build a tiny waveform-only caller of the exact installed native excitation library."""
import argparse,hashlib,json,os,pathlib,shutil,subprocess,sys,tarfile
P=pathlib.Path(__file__).resolve().parent;H=lambda b:hashlib.sha256(b).hexdigest()
p=argparse.ArgumentParser();p.add_argument('--source-tar',type=pathlib.Path,required=True);p.add_argument('--runtime-library-directory',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args()
assert H(a.source_tar.read_bytes())=='72dced308943e121c4a9e111656f28871049d98260ceddc6ffd1bebecd8ec885'
libdir=a.runtime_library_directory.resolve();lib=libdir/'libopenEMS.so.0.0.35'
assert H(lib.read_bytes())=='ab9981423700d01568c94f05319d38c42b133d74cbfcecdd7ed6e0f656c53292'
out=a.output.resolve();out.mkdir(parents=True,exist_ok=False);(out/'tools').mkdir()
members={'/openEMS/FDTD/excitation.h':'excitation.h','/openEMS/tools/constants.h':'tools/constants.h'};source=[]
with tarfile.open(a.source_tar)as t:
 for suffix,name in members.items():
  matches=[v for v in t.getmembers()if v.name.endswith(suffix)];assert len(matches)==1
  b=t.extractfile(matches[0]).read();(out/name).write_bytes(b);source.append({'archiveMember':matches[0].name,'sha256':H(b)})
 cpp=next(v for v in t.getmembers()if v.name.endswith('/openEMS/FDTD/excitation.cpp'));b=t.extractfile(cpp).read();assert H(b)=='d118a0d909f44a5228447011983d16a164417eaf6828befa503aea0f9685e60c';source.append({'archiveMember':cpp.name,'sha256':H(b)})
assert H((out/'excitation.h').read_bytes())=='50d48ca9e544e845c8c6607c558128553ae2691dfd0f33acc135521ff40fe05a'
for name in ['native-waveform.cpp','audit-waveforms.py']:shutil.copyfile(P/name,out/name)
env=dict(os.environ);env.pop('LD_PRELOAD',None);env['LD_LIBRARY_PATH']=str(libdir)
commands=[]
def run(args,stdout_file=None):
 q=subprocess.run([str(v)for v in args],cwd=out,env=env,capture_output=True,text=True,timeout=60);commands.append({'argv':[str(v)for v in args],'exitCode':q.returncode})
 assert q.returncode==0,(args,q.stderr,q.stdout)
 if stdout_file:(out/stdout_file).write_text(q.stdout)
 return q.stdout
run(['g++','-std=c++17','-O2','-I',out,out/'native-waveform.cpp','-L',libdir,'-Wl,-rpath,'+str(libdir),'-l:libopenEMS.so.0.0.35','-o',out/'native-waveform'],'compile.log')
for name,f0,fc in [('old',5000000000,5000000000),('baseband',0,10000000000)]:run([out/'native-waveform',f0,fc,'1.263777315682e-14',out/name],name+'.json')
print(run([sys.executable,out/'audit-waveforms.py','--directory',out,'--native-library',lib], 'audit.stdout'))
(out/'reproduction-receipt.json').write_text(json.dumps({'passed':True,'sourceTarSha256':H(a.source_tar.read_bytes()),'nativeLibrarySha256':H(lib.read_bytes()),'extractedSourceMembers':source,'commands':commands,'noPreload':True,'noFDTDFieldSolver':True,'nativeOrBoardChanged':False},indent=2)+'\n')
