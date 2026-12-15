#!/usr/bin/env python3
"""Real no-march operator readback: equivalent resistor edges, no accepted-source-power inference."""
import base64,zlib,pathlib,struct,numpy as np,json,subprocess,os,shutil,hashlib,resource
from xml.etree import ElementTree as E
p=pathlib.Path(__file__).parent;rt=pathlib.Path('/workspace/hdmi-ms-em-runtime/root/usr');sha=lambda b:hashlib.sha256(b).hexdigest();reports=[]
for name in ['fine25','fine100','fine400','fine200']:
 assert shutil.disk_usage(p).free>2**31
 out=p/('operator2-'+name);assert not out.exists();out.mkdir();raw=(p/name/'deck.xml').read_bytes();(out/'deck.xml').write_bytes(raw)
 with (out/'solver.log').open('wb') as log:
  q=subprocess.run([str(rt/'bin/openEMS'),'deck.xml','--no-simulation','--debug-operator','--disable-dumps','--engine=multithreaded','--numThreads=1'],cwd=out,env=dict(os.environ,LD_LIBRARY_PATH=str(rt/'lib/x86_64-linux-gnu'),OMP_NUM_THREADS='1'),stdout=log,stderr=subprocess.STDOUT,timeout=10,preexec_fn=lambda:resource.setrlimit(resource.RLIMIT_FSIZE,(8*2**20,8*2**20)))
 assert q.returncode in (0,1);log=(out/'solver.log').read_text();assert 'preprocessing only' in log and 'Timestep:'not in log
 dump=(out/'operator_dump.vtr').read_bytes();t=E.fromstring(dump);arrays={};coords=[]
 for ar in t.findall('.//DataArray'):
  text=''.join((ar.text or '').split());n=struct.unpack('<I',base64.b64decode(text[:8])[:4])[0];hs=4*(3+n);cut=4*((hs+2)//3);head=base64.b64decode(text[:cut]);vals=struct.unpack('<'+'I'*(3+n),head[:hs]);data=base64.b64decode(text[cut:]);chunks=[];off=0
  assert t.get('compressor')=='vtkZLibDataCompressor' and t.get('header_type')=='UInt32' and t.get('byte_order')=='LittleEndian'
  for size in vals[3:]:chunks.append(zlib.decompress(data[off:off+size]));off+=size
  dtype={'Float32':'<f4','Float64':'<f8'}[ar.get('type')];v=np.frombuffer(b''.join(chunks),dtype=dtype)
  if ar.get('Name') in ['vv','vi']:arrays[ar.get('Name')]=v
  if ar in t.findall('.//Coordinates/DataArray'):coords.append(v)
 deck=E.fromstring(raw);axes=[np.fromstring(deck.find('.//'+k+'Lines').text,sep=',') for k in 'XYZ'];assert len(coords)==3
 assert all(np.max(abs(v/1000-a))<1e-12 for a,v in zip(coords,axes))
 dims=tuple(len(v) for v in axes[::-1])+(3,);vv=arrays['vv'].reshape(dims);vi=arrays['vi'].reshape(dims);loads=[]
 for le in deck.findall('.//LumpedElement'):
  R=float(le.get('R'));b=le.find('Primitives/Box');y=float(b.find('P1').get('Y'));j=int(np.argmin(abs(axes[1]-y)));w=vv[:-1,j,:,2].astype(float);v=vi[:-1,j,:,2].astype(float);assert np.all((w> -1)&(w<1)&(v>0))
  redges=v/(1-w);req=1/np.sum(1/np.sum(redges,axis=0));assert abs(req/R-1)<1e-5
  loads.append({'name':le.get('Name'),'xmlResistanceOhm':R,'nativeEdgeResistanceRangeOhm':[float(redges.min()),float(redges.max())],'seriesEdgesPerBranch':len(redges),'parallelBranches':len(redges[0]),'nativeEquivalentResistanceOhm':float(req),'relativeError':float(req/R-1)})
 files={f.name:sha(f.read_bytes()) for f in out.iterdir() if f.is_file()}
 reports.append({'case':name,'deckSha256':sha(raw),'operatorSha256':sha(dump),'noMarch':True,'loads':loads,'filesSha256':files})
(p/'native-load-operator-proof.json').write_text(json.dumps({'scope':'Actual new reference operator coefficients, NOT historical source or board operator. Series/parallel reductions apply only to these uniform rectangularZ resistors. No net source power/incident normalization inferred.','solverSha256':sha((rt/'bin/openEMS').read_bytes()),'reports':reports},indent=2)+'\n')
print((p/'native-load-operator-proof.json').read_text())
