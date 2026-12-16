#!/usr/bin/env python3
import sys,io,json,hashlib,re,xml.etree.ElementTree as E
from pathlib import Path
here=Path(__file__).resolve().parent;tools=Path('/workspace/hdmi-si/handoff/hdmi-55x40/new-dut-fixture/vip699-process-model');sys.path.insert(0,str(tools));from manufacturing_deck import load_deck
meta=json.loads(Path('/workspace/hdmi-ms-common4f-vip699/receipt.json').read_text());raw=load_deck('/workspace/hdmi-ms-common4f-vip699');assert hashlib.sha256(raw).hexdigest()==meta['deckSha256']=='28a4d36e98362e7ab5bacf34033a7fd869188814992860e30410d420707bfef8'
# Only capture compact rawproperty snippets; no deck output or solver call.
props={}
for tag in ['ProbeBox','LumpedElement','Excitation']:
 for match in re.finditer(('<'+tag+r'\b(?=[^>]*\bName=)[^>]*>.*?</'+tag+'>').encode(),raw,re.S):
  e=E.fromstring(match[0]);props[e.get('Name')]=e
checks=[]
for p in meta['sourceAndReceiverPorts']:
 axis=p['axis'];sign=1 if p['NxyMm'][axis]>p['PxyMm'][axis]else -1;mid=(p['NxyMm'][axis]+p['PxyMm'][axis])/2
 for leg in ['P','N']:
  weight=sign if leg=='P'else -sign;uv=props[p['name']+'_'+leg+'_ut'];hi=props[p['name']+'_'+leg+'_it'];rr=props[p['name']+'_'+leg+'_R']
  assert uv.get('Type')=='0'and float(uv.get('Weight'))==weight and uv.get('NormDir')=='-1'
  assert hi.get('Type')=='1'and float(hi.get('Weight'))==weight and int(hi.get('NormDir'))==axis
  assert float(rr.get('R'))==50 and int(rr.get('Direction'))==axis
  box=uv.find('Primitives/Box');a=[float(box.find('P1').get(k))for k in ['X','Y','Z']];b=[float(box.find('P2').get(k))for k in ['X','Y','Z']]
  assert a[axis]<b[axis]and abs(a[2]-p['fixtureZmm'])<1e-12 and a[2]==b[2]
  assert min(abs(a[axis]-mid),abs(b[axis]-mid))<1e-12
  endpoint=p[leg+'xyMm'][axis];assert min(abs(a[axis]-endpoint),abs(b[axis]-endpoint))<1e-12
  rbox=rr.find('Primitives/Box');ibox=hi.find('Primitives/Box');center=(float(rbox.find('P1').get('XYZ'[axis]))+float(rbox.find('P2').get('XYZ'[axis])))/2
  assert abs(float(ibox.find('P1').get('XYZ'[axis]))-center)<1e-12 and abs(float(ibox.find('P2').get('XYZ'[axis]))-center)<1e-12
  checks.append(dict(port=p['name'],leg=leg,axis=axis,nativeVoltageAndCurrentWeight=weight,resistanceOhm=50,voltagePathEndpointsMm=[a,b],nativeCurrentPositiveOutward=True))
scriptBindings={n:hashlib.sha256((tools/n).read_bytes()).hexdigest()for n in ['reduce-vip-forward.py','audit-forward-time-loads.py','verify-completed-forward-binding.py','summarize-window-support.py','manufacturing_deck.py','runtime_deck.py']}
(here/'actual-probe-contract.json').write_text(json.dumps(dict(modelDeckSha256=meta['deckSha256'],independentLegChecks=checks,voltageProbeCount=16,currentProbeCount=16,resistorCount=16,scriptBindings=scriptBindings,noSolverRan=True,boardQualified=False),indent=2)+'\n');print('PASS actual16legs/32nativeprobe signs, paths and2x50ohm model contract')
