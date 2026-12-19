"""Independent final export readback. No upstream rotation calculation reused."""
from pathlib import Path
import argparse,csv,json,hashlib,zipfile,gzip,io
p=argparse.ArgumentParser();p.add_argument('--native',type=Path,required=True);p.add_argument('--cpl',type=Path,required=True);p.add_argument('--archive',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();h=Path(__file__).resolve().parents[4];sha=lambda b:hashlib.sha256(b).hexdigest();idx=json.loads((h/'original-ms-order-packet/file-index.json').read_bytes());oldpath=h/idx['files'][2]['relativeToHandoff'];old={r['Designator']:r for r in csv.DictReader(oldpath.open())};rows=list(csv.DictReader(a.cpl.open()));expected={'Q_CARRIER_DISCHARGE':0.,'U_CARRIER_LEVEL':270.,'U_CARRIER_I2C':270.,'U_CM4_PG1':180.,'U_GPIO_1V8':180.,'U_CPU_WARM':270.,'U_CARRIER_DISCHARGE':270.}
def audit(rows):
 assert len(rows)==265 and len({r['Designator']for r in rows})==265 and set(old)=={r['Designator']for r in rows};changed=[]
 for r in rows:
  ref=r['Designator'];s=old[ref];assert abs(float(r['Mid X'])-float(s['Mid X']))<1e-8 and abs(float(r['Mid Y'])-float(s['Mid Y']))<1e-8,(ref,'center');assert r['Layer'].lower()==s['Layer'].lower(),(ref,'side');want=expected.get(ref,float(s['Rotation']))%360;assert abs((float(r['Rotation'])-want+180)%360-180)<1e-9,(ref,'angle',want)
  if abs((float(r['Rotation'])-float(s['Rotation'])+180)%360-180)>1e-9:changed.append(ref)
 assert set(changed)==set(expected);return changed
changes=audit(rows);controls=[]
for label,mut in [('wrongChangedAngle',lambda q:q[0].update(Rotation=str((float(q[0]['Rotation'])+90)%360))),('wrongCenter',lambda q:q[0].update({'Mid X':str(float(q[0]['Mid X'])+.1)})),('wrongSide',lambda q:q[0].update(Layer='bottom'if q[0]['Layer'].lower()=='top'else'top')),('missingReference',lambda q:q.pop()),('duplicateReference',lambda q:q.append(dict(q[0])))]:
 q=[dict(v)for v in rows];mut(q)
 try:audit(q)
 except AssertionError:controls.append({'control':label,'rejected':True})
 else:raise AssertionError(label+' escaped')
original=h/'ms-connector-paste/actual-export-4f2e/module-gerbers.zip'
with zipfile.ZipFile(original)as s,zipfile.ZipFile(a.archive)as z:
 gs=[n for n in z.namelist()if n.endswith('.gbr')];assert len(gs)==13 and all(z.read(n)==s.read(n)for n in gs)
 for n in ['drill-L1-L6.drl','drill_npth.drl']:assert [v for v in z.read(n).decode().splitlines()if v!='G90']==[v for v in s.read(n).decode().splitlines()if v!='G90']
fabpath=h/'ms-connector-paste/actual-export-4f2e/native-fabrication-check.json';fab=json.loads(fabpath.read_bytes());assert fab['nativeSha256']=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6'and len(fab['checks'])==19 and all(c['passed']for c in fab['checks'])
fitpath=h/'prototype-order/evidence/import-audit/rotation/negative-controls.json';fit=json.loads(fitpath.read_bytes());assert len(fit)==11 and all(c['rejected']for c in fit)
raw=gzip.decompress(a.native.read_bytes());assert sha(raw)==fab['nativeSha256']
out={'scope':'Independent actual correctedCPL centers/sides/sevenknownsupplier-frameangles + exactunchangedartwork and existing19sourceCAMchecks. Strictmetadata admission is separatelyreviewed, not fabricated bythisrowcheck.','nativeSha256':sha(raw),'finalCplSha256':sha(a.cpl.read_bytes()),'originalCanonicalCplSha256':sha(oldpath.read_bytes()),'finalArchiveSha256':sha(a.archive.read_bytes()),'all265CentersSidesAndExpectedAnglesPass':True,'exactSevenChangedReferences':changes,'bottomAnglesUnchanged':True,'all13GerberMembersByteEqual':True,'drillCommandsUnchangedExceptHeaderG90Position':True,'existing19SourceCamChecksPass':True,'existingCamReceiptSha256':sha(fabpath.read_bytes()),'frozenElevenOrientationNegativeControlsAllReject':True,'elevenControlFileSha256':sha(fitpath.read_bytes()),'independentFiveRowMutationControls':controls,'physicalQualification':False};a.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
