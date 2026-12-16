import pathlib,json,struct,base64,zlib,hashlib,numpy as np
from xml.etree import ElementTree as E
p=pathlib.Path('/workspace/hdmi-ms-common4f-vip699');t=E.fromstring((p/'operator_dump.vtr').read_bytes());arr={};coords=[]
for q in t.findall('.//DataArray'):
 iscoord=q in t.findall('.//Coordinates/DataArray')
 if not iscoord and q.get('Name')not in ['vv','vi']:continue
 s=''.join(q.text.split());n=struct.unpack('<I',base64.b64decode(s[:8])[:4])[0];h=4*(3+n);cut=4*((h+2)//3);hdr=struct.unpack('<'+'I'*(3+n),base64.b64decode(s[:cut])[:h]);payload=base64.b64decode(s[cut:]);chunks=[];off=0
 for size in hdr[3:]:chunks.append(zlib.decompress(payload[off:off+size]));off+=size
 v=np.frombuffer(b''.join(chunks),dtype='<f8' if q.get('type')=='Float64' else '<f4')
 if iscoord:coords.append(v*1000)
 else:arr[q.get('Name')]=v
X,Y,Z=map(len,coords);pec=((arr['vv']==0)&(arr['vi']==0)).reshape(Z,Y,X,3);contract=json.loads((p/'process.contract.json').read_bytes());vip=set(contract['vipViaIds']);ctx=json.loads(__import__('gzip').decompress(pathlib.Path('/workspace/hdmi-ms-common4f-context/ALL.json.gz').read_bytes()));rows=[]
for v in ctx['viasWithNativeLandAndHoleDimensions']:
 if not v['net_name'].startswith(('HDMI0_TX','HDMI0_CLK')):continue
 a=[];radius=v['hole_diameter']/2
 if v['pcb_via_id'] in vip:
  for zz in [.5162,-.5162]:
   z=int(np.argmin(abs(coords[2]-zz)));assert abs(coords[2][z]-zz)<1e-9
   for axis in [0,1]:
    xs=(coords[0][:-1]+coords[0][1:])/2 if axis==0 else coords[0];ys=(coords[1][:-1]+coords[1][1:])/2 if axis==1 else coords[1];iy,ix=np.where((xs[None,:]-v['x'])**2+(ys[:,None]-v['y'])**2<(radius*.99)**2);assert len(ix)>0;flags=pec[z,iy,ix,axis];a.append({'faceZmm':zz,'axis':axis,'sampleCount':len(ix),'PECsamples':int(flags.sum())});assert flags.all()
 else:
  # Central 99%-radius core is strictly away from approximated barrel inner boundaries.
  for axis in [0,1]:
   xs=(coords[0][:-1]+coords[0][1:])/2 if axis==0 else coords[0];ys=(coords[1][:-1]+coords[1][1:])/2 if axis==1 else coords[1];iy,ix=np.where((xs[None,:]-v['x'])**2+(ys[:,None]-v['y'])**2<(radius*.99)**2);assert len(ix)>0;zs=np.where(abs(coords[2])<=.5162+1e-12)[0];flags=pec[zs[:,None],iy[None,:],ix[None,:],axis];a.append({'axis':axis,'coreRadiusMm':radius*.99,'sampleCount':int(flags.size),'PECsamples':int(flags.sum())});assert not flags.any()
 rows.append({'viaId':v['pcb_via_id'],'class':'VIPbothcaps' if v['pcb_via_id'] in vip else 'OPEN','checks':a})
(p/'critical-cap-open-operator-check.json').write_text(json.dumps({'operatorSha256':hashlib.sha256((p/'operator_dump.vtr').read_bytes()).hexdigest(),'criticalVias':rows,'all14VIPFaceSamplesPEC':True,'bothOpenCentralCoresNonPEC':True,'scope':'Actual criticalelectrode capface/openborecore samples; doesnot assertallremoteholesresolved or physicalfactorycaps.'},indent=2)+'\n');print('PASS14capped/2open criticaloperatorchecks')
