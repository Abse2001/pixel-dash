#!/usr/bin/env python3
"""Stage all four lanes and two drives; never invoke solver or overwrite a directory."""
import argparse,pathlib,json,subprocess,hashlib,gzip,copy,shutil,sys
from xml.etree import ElementTree as E
p=argparse.ArgumentParser();p.add_argument('contexts',type=pathlib.Path);p.add_argument('native',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);p.add_argument('--expected-native-sha256',required=True);p.add_argument('--expected-builder-sha256',required=True);p.add_argument('--builder',type=pathlib.Path);p.add_argument('--max-cells',type=int,default=5000000);a=p.parse_args();here=pathlib.Path(__file__).resolve().parent;sha=lambda b:hashlib.sha256(b).hexdigest();builder=a.builder or here/'build-dut.py';assert sha(builder.read_bytes())==a.expected_builder_sha256
raw=a.native.read_bytes();raw=gzip.decompress(raw) if a.native.suffix=='.gz' else raw;assert sha(raw)==a.expected_native_sha256
receipt=json.loads((a.contexts/'receipt.json').read_bytes());assert receipt['nativeSha256']==a.expected_native_sha256;assert not a.output.exists();a.output.mkdir();rows=[]
for lane in ['TX0','TX1','TX2','CLK']:
 assert shutil.disk_usage(a.output).free>2**31
 case=a.output/(lane+'-forward');args=[str(builder),str(a.contexts/(lane+'.json.gz')),str(a.native),str(case),'--expected-native-sha256',a.expected_native_sha256,'--expected-context-sha256',receipt['lanes'][lane]['geometryPayloadSha256'],'--via-wall-mm','.025','--tan-delta','0','--max-cells',str(a.max_cells)]
 q=subprocess.run([sys.executable,*args],capture_output=True,text=True);(a.output/(lane+'-generator.log')).write_text(q.stdout+q.stderr)
 if q.returncode:
  rows.append({'lane':lane,'forwardStagePassed':False,'exit':q.returncode});continue
 r=json.loads((case/'receipt.json').read_bytes());data=gzip.decompress((case/'deck.xml.gz').read_bytes());t=E.fromstring(data);assert E.tostring(t)==data
 props=t.find('.//Properties');ex=next(v for v in props if v.tag=='Excitation');old=copy.deepcopy(ex);receiver=next(v for v in props if v.get('Name')=='receiver_R');port=next(v for v in r['sourceAndReceiverPorts'] if v['name']=='receiver');vec=[0.,0.,0.];axis=port['axis'];vec[axis]=1 if port['NxyMm'][axis]>port['PxyMm'][axis] else -1
 ex.set('Excite',','.join(map(str,vec)));ex.remove(ex.find('Primitives'));ex.append(copy.deepcopy(receiver.find('Primitives')));reverse=E.tostring(t)
 # Prove reverse-drive staging changes no other element or geometry.
 index=list(props).index(ex);props.remove(ex);props.insert(index,old);assert E.tostring(t)==data
 rev=a.output/(lane+'-reverse');rev.mkdir();blob=gzip.compress(reverse,mtime=0);assert shutil.disk_usage(rev).free-len(blob)>2**31;(rev/'deck.xml.gz').write_bytes(blob);rr=copy.deepcopy(r);rr.update({'excitedPort':'receiver','forwardDeckSha256':sha(data),'deckSha256':sha(reverse),'compressedDeckSha256':sha(blob),'uncompressedDeckBytes':len(reverse),'compressedDeckBytes':len(blob),'reverseTransformScope':'Excitation vector and box only; all other source/load/copper/material/mesh elements byte-identical after restoring excitation.','reverseTransformSha256':sha(pathlib.Path(__file__).read_bytes())});(rev/'receipt.json').write_text(json.dumps(rr,indent=2)+'\n')
 rows.append({'lane':lane,'forwardStagePassed':True,'forwardDeckSha256':sha(data),'reverseDeckSha256':sha(reverse),'cells':r['mesh']['cells'],'coarseDraftOnly':True,'marchingRan':False})
(a.output/'all-lanes.json').write_text(json.dumps({'nativeSha256':a.expected_native_sha256,'builderSha256':a.expected_builder_sha256,'contextReceiptSha256':sha((a.contexts/'receipt.json').read_bytes()),'rows':rows,'allPassed':all(v['forwardStagePassed'] for v in rows),'physicalSimulationPassed':False},indent=2)+'\n');print((a.output/'all-lanes.json').read_text())
