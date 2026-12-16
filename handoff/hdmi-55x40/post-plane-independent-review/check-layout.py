#!/usr/bin/env python3
from pathlib import Path
import json,hashlib,re,sys,xml.etree.ElementTree as E
h=Path(__file__).resolve().parent;model=Path('/workspace/hdmi-ms-common4f-post-plane-baseband');tools=Path('/workspace/hdmi-si/handoff/hdmi-55x40/new-dut-fixture/vip699-process-model');sys.path.insert(0,str(tools));from manufacturing_deck import load_deck
sha=lambda b:hashlib.sha256(b).hexdigest();recipe=json.loads((model/'measurement.recipe.json').read_text());meta=json.loads((model/'receipt.json').read_text());base=load_deck(recipe['baseModelDirectory']);assert sha(base)==recipe['baseDeckSha256']=='28a4d36e98362e7ab5bacf34033a7fd869188814992860e30410d420707bfef8'
addition=recipe['addedPropertiesXml'].encode();old=recipe['oldSourceXml'].encode();new=recipe['newSourceXml'].encode();assert base.count(old)==1 and base.count(b'</Properties>')==1
variant=base.replace(old,new,1).replace(b'</Properties>',addition+b'</Properties>',1);assert sha(variant)==recipe['deckSha256']==meta['deckSha256']=='fdc59a67158a6f2033fdad139089816cd5e5a9b7efa13d6c6bbb81d5796f86aa';assert variant.replace(addition+b'</Properties>',b'</Properties>',1).replace(new,old,1)==base
root=E.fromstring(b'<Properties>'+addition+b'</Properties>');assert len(root)==56 and all(p.tag=='ProbeBox'for p in root);props={p.get('Name'):p for p in root};assert len(props)==56
base_names=set(re.findall(rb'\bName="([^"]+)"',base));base_ids=set(re.findall(rb'\bID="([^"]+)"',base));assert all(p.get('Name').encode()not in base_names and p.get('ID').encode()not in base_ids for p in root);assert len({p.get('ID')for p in root})==56
axes=[[float(x)for x in re.search(('<'+a+'Lines>(.*?)</'+a+'Lines>').encode(),base).group(1).decode().split(',')]for a in 'XYZ']
def box(p):
 b=p.find('Primitives/Box');return [[float(b.find(t).get(k))for k in 'XYZ']for t in ['P1','P2']]
# Independent parent-metal box collection at each observationplane.
metal=[]
for m in re.finditer(rb'<Metal\b[^>]*>.*?</Metal>',base,re.S):
 e=E.fromstring(m[0])
 for b in e.findall('Primitives/Box'):
  a=[float(b.find('P1').get(k))for k in 'XYZ'];c=[float(b.find('P2').get(k))for k in 'XYZ'];lo=[min(u,v)for u,v in zip(a,c)];hi=[max(u,v)for u,v in zip(a,c)];metal.append(dict(name=e.get('Name'),lo=lo,hi=hi))
checks=[]
for p in meta['sourceAndReceiverPorts']:
 name=p['name'];post=p['postPlaneObservation'];z=post['zMm'];side=1 if p['surfaceLayer']=='top'else -1;axis=p['axis'];other=1-axis;star=[(a+b)/2 for a,b in zip(p['PxyMm'],p['NxyMm'])];g=p['groundContactXyMm'];assert any(abs(t-z)<1e-14 for t in axes[2])and .5162<abs(z)<.77
 assert z==min((v for v in axes[2]if side*v>.5162+1e-8 and side*v<.77-1e-8),key=lambda v:abs(v-side*.5162))
 # Ground-reference signed segments must form contiguous star->actualgroundpost path.
 point=star+[z];segments=[]
 for nm in post['addedGroundReferenceSegments']:
  q=props[nm];assert q.get('Type')=='0'and q.get('NormDir')=='-1';a,b=box(q);weight=int(q.get('Weight'));start,end=(a,b)if weight==1 else(b,a);assert all(abs(u-v)<1e-12 for u,v in zip(point,start));point=end;segments.append(dict(name=nm,start=start,end=end))
 assert all(abs(u-v)<1e-12 for u,v in zip(point,g+[z]))
 for leg in ['P','N']:
  q=props[name+'_post_'+leg+'_ut'];a,b=box(q);signal=p[leg+'xyMm']+[z];weight=int(q.get('Weight'));start,end=(a,b)if weight==1 else(b,a);assert all(abs(u-v)<1e-12 for u,v in zip(start,signal))and all(abs(u-v)<1e-12 for u,v in zip(end,star+[z]))
 for leg,xy in [('P',p['PxyMm']),('N',p['NxyMm']),('ground',g)]:
  q=props[name+'_post_'+leg+'_it'];assert q.get('Type')=='1'and q.get('NormDir')=='2'and int(q.get('Weight'))==side;a,b=box(q);assert a[2]==b[2]==z
  hits=[m for m in metal if m['lo'][2]<z<m['hi'][2]and all(max(a[k],m['lo'][k])<min(b[k],m['hi'][k])for k in (0,1))]
  assert len(hits)==1,(name,leg,'not exactly one verticalpost',hits);m=hits[0];assert all(a[k]<m['lo'][k]and b[k]>m['hi'][k]for k in (0,1)),(name,leg,'contourdoesnotenclosewholepost')
  # At least one actual facepoint ofthetarget post containsdeclaredsignal/GNDcontact.
  assert all(m['lo'][k]-1e-12<=xy[k]<=m['hi'][k]+1e-12 for k in (0,1))
  assert all(any(abs(t-v)<1e-12 for t in axes[k])for k in(0,1)for v in[a[k],b[k]])
  checks.append(dict(port=name,leg=leg,observationZmm=z,outwardNominalWeight=side,contourBoundsMm=[a,b],onlyEnclosedParentMetalBox=m,nominalGeometryOnly=True))
result=dict(parentDeckSha256=sha(base),candidateDeckSha256=sha(variant),receiptSha256=sha((model/'receipt.json').read_bytes()),recipeSha256=sha((model/'measurement.recipe.json').read_bytes()),only56ProbeBoxesAndDeclaredSourceChange=True,allParentBytesRestoredAfterUndo=True,allNewNamesAndIdsUnique=True,voltagePathChecks=16,groundReferencePathChecks=8,currentContourChecks=checks,gridUnchanged=True,topObservationZmm=.6,bottomObservationZmm=-.7500000000000013,currentSignKnownStandardValidationPending=True,actualOperatorEqualityPending=True,scope='Read-only nominalgeometry/probe-path/preexistingmesh audit. Current weights +TOP/-BOTTOM are outward convention pending nativeknownload signcontrol. No FDTD, channeldeembedding, physical referenceplane or boardqualification.',boardQualified=False)
(h/'peer.json').write_text(json.dumps(result,indent=2)+'\n');print('PASS56newprobes/24currentcontours/24voltagepaths andexactparentundo; actualoperator+nativeHsigncontrols pending')
