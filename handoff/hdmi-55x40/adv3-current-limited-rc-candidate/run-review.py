#!/usr/bin/env python3
"""Fresh producer, real schemas/converter, independent CAM and wrong-data controls."""
import argparse,copy,hashlib,importlib.metadata,json,subprocess,sys
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('node_modules',type=Path);p.add_argument('carrier_contract',type=Path);p.add_argument('fresh_work',type=Path);a=p.parse_args()
assert not a.fresh_work.exists();a.fresh_work.mkdir(parents=True);here=Path(__file__).parent
sha=lambda b:hashlib.sha256(b).hexdigest()
pins={'circuit-json-to-gerber/dist/index.js':'dabd0fa247ad9ec90313c8d27994b4c7074022c237d3812c86aef1d4d092b3c2',
      'circuit-json-to-gerber/dist/chunk-GC3SJLDJ.js':'87ece7907a3ae96b0383b98e8e1296662c37a3c1e576274f93ddfd112496f46b',
      'circuit-json/dist/index.mjs':'546bb1db00b059ad9245990414e6403c47a0f9d9f9aa88ec30e5dc0094a48716',
      'tscircuit/node_modules/circuit-json/dist/index.mjs':'4319678c899a0165ebdf9b374310426c7c13b590f3977c68a5b76e125522b1b1'}
def verify():
    for f,h in pins.items():assert sha((a.node_modules/f).read_bytes())==h,f
verify();steps=[]
def run(label,args,expected=0,save=None):
    q=subprocess.run([str(x)for x in args],capture_output=True)
    assert q.returncode==expected,(label,q.returncode,q.stdout.decode(),q.stderr.decode())
    steps.append(dict(step=label,exitCode=q.returncode,expected=expected,stdoutSha256=sha(q.stdout),stderrSha256=sha(q.stderr)))
    if save:save.write_bytes(q.stdout)
generated=a.fresh_work/'generated'
run('actual-producer',[sys.executable,here/'build-candidate.py',generated])
run('conditional-electrical-contract',[sys.executable,here/'check-electrical.py',a.carrier_contract,generated/'electrical-contract.json'])
bun=a.node_modules/'.bin/bun';schemas=[a.node_modules/'circuit-json/dist/index.mjs',a.node_modules/'tscircuit/node_modules/circuit-json/dist/index.mjs']
for name in ['rc.fragment','top.coupon','bottom.coupon']:
    run(name+'-both-real-schemas',[bun,here/'validate-coupon.mjs',generated/(name+'.json'),*schemas],save=generated/(name+'-schema.json'))
pgrows=generated/'pg-schema-input.json';pgrows.write_text(json.dumps([json.loads((generated/'pg-source.proposed.json').read_bytes())]))
run('pg-source-both-real-schemas',[bun,here/'validate-coupon.mjs',pgrows,*schemas],save=generated/'pg-schema.json')
for side in ['top','bottom']:
    coupon=generated/(side+'.coupon.json');cam=generated/(side+'-cam')
    run(side+'-actual-converter',[bun,here/'export-coupon.mjs',coupon,cam,a.node_modules/'circuit-json-to-gerber/dist/index.js'],save=generated/(side+'-converter.json'))
    run(side+'-independent-primary-and-CAM',[sys.executable,here/'check-coupon.py',side,coupon,cam,generated/(side+'-review.json')])
controls=[];base=json.loads((generated/'top.coupon.json').read_bytes());neg=a.fresh_work/'negative';neg.mkdir()
for label in ['Cu-radius','mask-omitted','mask-025','square-paste','wrong-L-device','mirrored-ball-map','ball-name-duplicate','ON-grounded','missing-Cu']:
    rows=copy.deepcopy(base)
    if label=='Cu-radius':
        next(q for q in rows if q['type']=='pcb_smtpad')['radius']=.105
    elif label in ['mask-omitted','mask-025']:
        q=next(q for q in rows if q['type']=='pcb_smtpad')
        if label=='mask-omitted':del q['soldermask_margin']
        else:q['soldermask_margin']=.025
    elif label=='square-paste':
        q=next(q for q in rows if q['type']=='pcb_solder_paste');pad=next(t for t in rows if t.get('pcb_smtpad_id')==q['pcb_smtpad_id'] and t['type']=='pcb_smtpad');x,y=pad['x'],pad['y']
        q['points']=[dict(x=x+dx,y=y+dy)for dx,dy in [(-.105,-.105),(.105,-.105),(.105,.105),(-.105,.105)]]
    elif label=='wrong-L-device':next(q for q in rows if q['type']=='source_component')['manufacturer_part_number']='TPS22950LYBHR'
    elif label=='mirrored-ball-map':
        for q in rows:
            if 'x'in q:q['x']=-q['x']
            for pt in q.get('points',[]):pt['x']=-pt['x']
    elif label=='ball-name-duplicate':next(q for q in rows if q['type']=='source_port')['name']='A2'
    elif label=='ON-grounded':next(q for q in rows if q['type']=='source_port')['subcircuit_connectivity_map_key']='adv3rc_GND'
    elif label=='missing-Cu':rows.remove(next(q for q in rows if q['type']=='pcb_smtpad'))
    folder=neg/label;folder.mkdir();file=folder/'coupon.json';file.write_text(json.dumps(rows));cam=folder/'cam'
    run(label+'-actual-converter',[bun,here/'export-coupon.mjs',file,cam,a.node_modules/'circuit-json-to-gerber/dist/index.js'])
    report=folder/'report.json'
    run(label+'-expected-rejection',[sys.executable,here/'check-coupon.py','top',file,cam,report],expected=1)
    result=json.loads(report.read_bytes());assert result['errors']
    controls.append(dict(case=label,rejected=True,errors=result['errors'],inputSha256=sha(file.read_bytes()),reportSha256=sha(report.read_bytes()),
                         plottedSymmetryAloneNotBallIdentity=label=='mirrored-ball-map'))
(a.fresh_work/'negative-controls.json').write_text(json.dumps(controls,indent=2)+'\n')
verify()
tools=[q for q in here.iterdir()if q.suffix in ['.py','.mjs']]
out=dict(scope=__doc__,javascriptImplementationSha256=pins,reviewToolsSha256={q.name:sha(q.read_bytes())for q in sorted(tools)},
         versions={n:importlib.metadata.version(n)for n in ['gerbonara','shapely']},steps=steps,
         all77SourceFragmentFieldsRetainedBothSchemas=True,topAndBottom26CouponRowsRetainedBothSchemas=True,
         actual6CuMaskPasteBothSidesPassed=True,nineWrongDataControlsRejected=True,
         actualNativeBoardOrProductionToolsWritten=False,nativeAdopted=False,fullBoardCamPassed=False,manufacturingHold=True)
(a.fresh_work/'replay-receipt.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(dict(steps=len(steps),negativeControls=len(controls),passed=True)))
