#!/usr/bin/env python3
"""Reject synthetic over-limit, uncertainty, missing-evidence and hash cases."""
import argparse, hashlib, json, pathlib, subprocess, sys, tempfile
p=argparse.ArgumentParser(description=__doc__);p.add_argument('dc_report',type=pathlib.Path);a=p.parse_args()
here=pathlib.Path(__file__).resolve().parent;script=here.parent/'review-tlv75518-thermal.py'
with tempfile.TemporaryDirectory() as temp:
    root=pathlib.Path(temp);capture=root/'synthetic.txt'
    capture.write_text('SYNTHETIC TEST ONLY - NOT A HARDWARE MEASUREMENT\n')
    base=dict(estimatedJunctionC=120,uncertaintyC=1,ambientC=85,boardSerial='synthetic-test',
              fittedPart='TLV75518PDRVR',measurementMethod='synthetic test',uncertaintyBasis='synthetic test',
              powerCornerEvidence='synthetic test',cornerCoverage='synthetic test',captureFile='synthetic.txt',
              captureSha256=hashlib.sha256(capture.read_bytes()).hexdigest())
    cases={'archivedOverLimit':dict(base,estimatedJunctionC=129.14021170713863),
           'uncertaintyCrossesLimit':dict(base,estimatedJunctionC=124,uncertaintyC=2),
           'belowCornerAmbient':dict(base,ambientC=25),'missingMeasurement':{},
           'captureHashMismatch':dict(base,captureSha256='0'*64)}
    results={}
    for name,data in cases.items():
        record=root/'measurement.json';record.write_text(json.dumps(data))
        run=subprocess.run([sys.executable,str(script),'--dc-report',str(a.dc_report.resolve()),
                            '--measurement',str(record)],capture_output=True,text=True)
        result=json.loads(run.stdout)
        assert run.returncode==1 and not result['measurementBoundCheck']['passed'] and not result['physicalEvidencePassed']
        results[name]=dict(exitCode=run.returncode,errors=result['measurementBoundCheck']['errors'],physicalEvidencePassed=False)
    (here/'negative-controls.json').write_text(json.dumps(dict(scope='Synthetic negative controls only; no measured records created.',
        checkerSha256=hashlib.sha256(script.read_bytes()).hexdigest(),cases=results),indent=2)+'\n')
print('PASS five synthetic negative controls; physical evidence remains unavailable')
