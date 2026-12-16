#!/usr/bin/env python3
"""Independent VTK block-validated existing-operator comparison. Never launches a solver."""
import pathlib,argparse,json,hashlib,xml.etree.ElementTree as E,base64,zlib,struct,re,math
p=argparse.ArgumentParser();p.add_argument('original',type=pathlib.Path);p.add_argument('patched',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);a=p.parse_args();H=lambda b:hashlib.sha256(b).hexdigest()
def decode(folder):
 run=json.loads((folder/'run.json').read_bytes());assert run['success'] and run['guardStop'] is None and run['marchingRan'] is False
 for n,h in run['files'].items():assert H((folder/n).read_bytes())==h
 xml=E.fromstring((folder/'operator_dump.vtr').read_bytes());assert xml.attrib['byte_order']=='LittleEndian' and xml.attrib['header_type']=='UInt32' and xml.attrib['compressor']=='vtkZLibDataCompressor';assert xml.attrib['type']=='RectilinearGrid';out={};coords=xml.findall('.//Coordinates/DataArray');ext=[int(v) for v in xml.find('RectilinearGrid').get('WholeExtent').split()];dims=[ext[2*k+1]-ext[2*k]+1 for k in range(3)];num=math.prod(dims)
 for q in xml.findall('.//DataArray'):
  text=''.join((q.text or '').split());head4=base64.b64decode(text[:8]);blocks=struct.unpack('<I',head4[:4])[0];headerBytes=4*(3+blocks);encodedHeader=4*((headerBytes+2)//3);headerRaw=base64.b64decode(text[:encodedHeader]);assert len(headerRaw)==headerBytes;v=struct.unpack('<'+'I'*(3+blocks),headerRaw);assert v[0]==blocks;packed=base64.b64decode(text[encodedHeader:]);offset=0;parts=[]
  for i,count in enumerate(v[3:]):
   data=zlib.decompress(packed[offset:offset+count]);offset+=count;assert len(data)==(v[2] if i==blocks-1 else v[1]);parts.append(data)
  assert offset==len(packed);raw=b''.join(parts);typ=q.get('type');fmt,width={'Float32':('f',4),'Float64':('d',8)}[typ];values=list(struct.unpack('<'+fmt*(len(raw)//width),raw));assert all(math.isfinite(x) for x in values)
  if q in coords:
   i=coords.index(q);name='coordinate_'+str(i);assert len(values)==dims[i] and all(y>x for x,y in zip(values,values[1:]));components=1
  else:name=q.get('Name');components=int(q.get('NumberOfComponents','1'));assert len(values)==num*components
  assert name not in out;out[name]={'raw':raw,'type':typ,'components':components,'valueCount':len(values)}
 return run,dims,out
r0,d0,x=decode(a.original);r1,d1,y=decode(a.patched);assert d0==d1 and set(x)==set(y);rows=[]
for name,q in x.items():
 w=y[name];assert q==w,name;rows.append({'name':name,'type':q['type'],'components':q['components'],'values':q['valueCount'],'payloadSha256':H(q['raw']),'exactBytesEqual':True})
assert len(rows)==8;assert (a.original/'deck.xml').read_bytes()==(a.patched/'deck.xml').read_bytes();assert r0['solverSha256']==r1['solverSha256'] and r0['originalCSXCADSha256']==r1['originalCSXCADSha256'];assert r0['preloadSha256'] is None and r1['preloadSha256']=='a10a7a8170c55dc0e4009587bf3520eb45a407eedf134228bc7db744516f011d';matches=re.findall(r'AABB_CULL_UPDATE_RECEIPT supported=(\d+) fallback=(\d+)',(a.patched/'solver.log').read_text());assert matches and int(matches[-1][0])>0
report={'reviewerSha256':H(pathlib.Path(__file__).read_bytes()),'sameControlDeckSha256':H((a.original/'deck.xml').read_bytes()),'nativeSolverSha256':r0['solverSha256'],'csxcadSha256':r0['originalCSXCADSha256'],'shimSha256':r1['preloadSha256'],'operatorGridDimensions':d0,'allEightDecodedArraysByteEqual':True,'arrays':rows,'allDeclaredVtkBlocksSizesAndFiniteValuesValidated':True,'originalRawVtrSha256':H((a.original/'operator_dump.vtr').read_bytes()),'patchedRawVtrSha256':H((a.patched/'operator_dump.vtr').read_bytes()),'supportedFallbackCounts':[int(v) for v in matches[-1]],'fullBoardOperatorEqualityEstablished':False,'fieldMarchingComparedByThisReview':False,'solverLaunchedByReviewer':False,'scope':'Existing representative all-axis signed-extrusion concavity/transformed fallback control operator only; exact array equality is not full-board or field/calibration admission.'};a.output.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
