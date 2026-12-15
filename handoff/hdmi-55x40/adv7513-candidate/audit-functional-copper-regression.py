#!/usr/bin/env python3
"""Actual rendered component partitions: every old surviving functional pad relationship must remain."""
import argparse,json,hashlib
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('before',type=Path);p.add_argument('after',type=Path);p.add_argument('output',type=Path);a=p.parse_args();raw0=a.before.read_bytes();raw=a.after.read_bytes();x=json.loads(raw0);y=json.loads(raw);aa={q['net']:q['groups']for q in x['components']};bb={q['net']:q['groups']for q in y['components']};splits=[];missing=[]
for net,gs in aa.items():
 lookup={pad:i for i,g in enumerate(bb.get(net,[]))for pad in g['pads']}
 for i,g in enumerate(gs):
  by={}
  for pad in g['pads']:
   if pad not in lookup:missing.append(dict(net=net,pad=pad));continue
   by.setdefault(lookup[pad],[]).append(pad)
  if len(by)>1:splits.append(dict(net=net,oldGroup=i,afterGroups=by))
main=next(q['groups']for q in y['components']if q['net']=='GND');avc=[q for q in main if any(z.startswith('U_VIDEO_ISO.')for z in q['pads'])];assert len(avc)==1 and len([z for z in avc[0]['pads']if z.startswith('U_VIDEO_ISO.')])==17;ilim=[q for q in main if'U_ADV_1V8.ILIM'in q['pads']];assert len(ilim)==1
r=dict(inputSha256=x['circuitSha256'],candidateSha256=y['circuitSha256'],producerSha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),inputActualReportSha256=hashlib.sha256(raw0).hexdigest(),candidateActualReportSha256=hashlib.sha256(raw).hexdigest(),functionalPadGroupSplits=splits,missingPreviouslyPhysicalFunctionalPads=missing,all17AvcGroundBallsStillMainGroup=True,ilimSharesMainGroundWithCpu='U1.A1'in ilim[0]['pads'],passed=not splits and not missing,notFullElectricalOrManufacturingApproval=True);a.output.write_text(json.dumps(r,indent=2)+'\n');print('functional splits',len(splits),'missing',len(missing),'ILIMmain',r['ilimSharesMainGroundWithCpu'])
