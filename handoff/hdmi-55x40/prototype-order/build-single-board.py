#!/usr/bin/env python3
"""Prepare/verify the normal55x40MS7210 single-board order files. No panelizing.
The production Gerber geometry is byte-identical to the reviewed real export.
Only two optional drawing files are left out and G90 is moved into drill headers.
"""
import argparse,collections,csv,hashlib,io,json,lzma,zipfile
from pathlib import Path
HERE=Path(__file__).resolve().parent;HAND=HERE.parent;H=lambda b:hashlib.sha256(b).hexdigest()
NATIVE='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6'
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--verify-only',action='store_true');a=p.parse_args()
out=HERE/'single-board';out.mkdir(exist_ok=True)
idx=json.loads((HAND/'original-ms-order-packet/file-index.json').read_bytes());assert idx['nativeSha256']==NATIVE
data=[]
for e in idx['files']:
    b=(HAND/e['relativeToHandoff']).read_bytes();assert H(b)==e['sha256'] and len(b)==e['bytes'];data.append(b)
with zipfile.ZipFile(io.BytesIO(data[0])) as z:original={n:z.read(n) for n in z.namelist()}
assert len(original)==17
actual={n:b for n,b in original.items() if n not in ('F_Fab.gbr','B_Fab.gbr')}
drill_receipts=[]
for n in ('drill-L1-L6.drl','drill_npth.drl'):
    s=actual[n].decode().splitlines();assert s.count('G90')==1 and s.count('%')==1
    before=[l for l in s if l.startswith(('T','X'))];s.remove('G90');s.insert(s.index('%'),'G90')
    assert [l for l in s if l.startswith(('T','X'))]==before
    actual[n]=('\n'.join(s)+'\n').encode()
    drill_receipts.append(dict(member=n,allToolDefinitionsSelectionsAndCoordinatesUnchanged=True,holeCount=sum(l.startswith('X') for l in s),absoluteModeInHeader=True))
assert [r['holeCount'] for r in drill_receipts]==[1027,4]
assert all(actual[n]==original[n] for n in actual if n.endswith('.gbr'))
assert len(actual)==15 and actual['Edge_Cuts.gbr']==original['Edge_Cuts.gbr']
assert all(v in actual['Edge_Cuts.gbr'] for v in (b'X-27500000Y020000000',b'X027500000Y-20000000'))

bom=list(csv.DictReader(io.StringIO(data[1].decode())));cpl=list(csv.DictReader(io.StringIO(data[2].decode())))
assert len(bom)==len(cpl)==265 and {r['Designator'] for r in bom}=={r['Designator'] for r in cpl}
ov=json.loads((HERE/'procurement-overlay.json').read_bytes());candidate=json.loads((HERE/'evidence/parts/pmic-carrier-candidate.json').read_bytes());proof=(HERE/'evidence/parts/pmic-manufacturer-proof.json').read_bytes()
assert ov['engineeringAdopted'] and ov['nativeSha256']==NATIVE
assert (ov['sourceMpn'],ov['assemblyMpn'],ov['assemblyLcsc'])==('TPS65217DRSLR','TPS65217DRSLT','C544571')
assert candidate['manufacturerProofSha256']==H(proof) and json.loads(proof)['sameDVariantSameRSL48']
assert candidate['freshPublicCandidate']['positiveExactQuantityEstablished'] and candidate['candidateLcscIdentity']['code']=='C544571'
controls=json.loads((HERE/'evidence/parts/pmic-candidate-validation.json').read_bytes());assert controls['passed'] and all(q['rejected'] for q in controls['controls'])
groups=collections.defaultdict(list)
for r in bom:
    mpn,code=r['Manufacturer Part'],r['LCSC Part #']
    if r['Designator']=='U_PMIC':assert (mpn,code)==('TPS65217DRSLR','C702315');mpn,code='TPS65217DRSLT','C544571'
    groups[mpn,code].append(r['Designator'])
assert len(groups)==53
br=[]
for (mpn,code),refs in sorted(groups.items()):
    package='VQFN-48-EP(6x6)' if mpn=='TPS65217DRSLT' else next(q['value'] for q in json.loads((HAND/'ms-populated-supplier-identity'/f'{code}-product.json').read_bytes())['additionalProperty'] if q['name']=='Package')
    br.append({'Comment':mpn,'Designator':','.join(sorted(refs)),'Footprint':package,'LCSC Part #':code})
cr=[{'Designator':r['Designator'],'Mid X':f"{float(r['Mid X']):.8f}",'Mid Y':f"{float(r['Mid Y']):.8f}",'Layer':r['Layer'].title(),'Rotation':r['Rotation']} for r in cpl]
def csv_bytes(rows,fields):
    s=io.StringIO();w=csv.DictWriter(s,fieldnames=fields,lineterminator='\n');w.writeheader();w.writerows(rows);return s.getvalue().encode()
payloads={'BOM.csv':csv_bytes(br,['Comment','Designator','Footprint','LCSC Part #']),'CPL.csv':csv_bytes(cr,['Designator','Mid X','Mid Y','Layer','Rotation'])}
archive=out/'MS7210-CM4-55x40-gerbers.zip'
if not a.verify_only:
    for n,b in payloads.items():(out/n).write_bytes(b)
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for n,b in sorted(actual.items()):
            zi=zipfile.ZipInfo(n,date_time=(2026,12,16,0,0,0));zi.compress_type=zipfile.ZIP_DEFLATED;z.writestr(zi,b,compresslevel=9)
with zipfile.ZipFile(archive) as z:
    assert set(z.namelist())==set(actual) and z.testzip() is None
    assert all(z.read(n)==b for n,b in actual.items())
for n,b in payloads.items():assert (out/n).read_bytes()==b
# Read actual generated assembly files back, independent of in-memory row lists.
rb=list(csv.DictReader((out/'BOM.csv').open()));rc=list(csv.DictReader((out/'CPL.csv').open()))
refs=[q for r in rb for q in r['Designator'].split(',')]
assert len(refs)==len(set(refs))==len(rc)==265 and set(refs)=={r['Designator'] for r in rc}
assert max(len(r['Designator'].split(',')) for r in rb)<=200
old={r['Designator']:r for r in cpl}
for r in rc:
    s=old[r['Designator']];assert abs(float(r['Mid X'])-float(s['Mid X']))<1e-8 and abs(float(r['Mid Y'])-float(s['Mid Y']))<1e-8
    assert r['Layer'].lower()==s['Layer'] and float(r['Rotation'])==float(s['Rotation'])
# Exact supplier import audit is a separate assembly-release gate, never inferred from raw native angles.
import_dir=HERE/'evidence/import-audit'
import_audit=json.loads((import_dir/'result.json').read_bytes())
import_rotation=json.loads((import_dir/'rotation/summary.json').read_bytes())
assert import_audit['offlineImportAuditCompleted'] and import_audit['nativeSha256']==NATIVE
assert import_rotation['bomSha256']==H((out/'BOM.csv').read_bytes()) and import_rotation['cplSha256']==H((out/'CPL.csv').read_bytes())
assert import_rotation['candidateCplSha256']==H((import_dir/'rotation/supplier-reference-CPL.csv').read_bytes())
assert import_audit['headerLogicalContactAdaptersVerified']==200 and import_audit['criticalPrimaryLandArbitrationPassed']
fab=json.loads((HAND/'ms-connector-paste/actual-export-4f2e/native-fabrication-check.json').read_bytes());assert fab['nativeSha256']==NATIVE and fab['fabricationArtworkChecksPassed'] and len(fab['checks'])==19 and all(r['passed'] for r in fab['checks'])
si=json.loads((HERE/'evidence/si-final/result.json').read_bytes());assert si['nativeSha256']==NATIVE and si['exact57OriginalRecordsBindingPassed'] and si['allFourGeometryAndTimingScreensExecuted'] and si['fourActual2DNominalSlices10And5umExecuted']
wire=json.loads((HERE/'evidence/software/actual-wire-test.json').read_bytes());assert wire['passed'] and wire['writesCompared']==50 and not wire['hardwareAccessed']
im=json.loads((HAND/'ms108-wire-order/completed-image-receipt.json').read_bytes());assert im['checksPassed']==110 and im['nativeHardwareContextSha256']==NATIVE
image=HAND/'ms108-wire-order'/im['imageFile'];assert H(image.read_bytes())==im['compressedSha256'];h=hashlib.sha256();count=0
with lzma.open(image,'rb') as f:
    while b:=f.read(1048576):h.update(b);count+=len(b)
assert h.hexdigest()==im['decompressedSha256'] and count==im['decompressedBytes']
result=dict(engineeringPrototypeOrderFilesReady=False,fabricationPacketChecksPassed=True,assemblyOrderReleasePassed=False,offlineSupplierImportAuditCompleted=True,supplierReferenceAngleChangesPrepared=7,supplierReferenceCplSha256=import_rotation['candidateCplSha256'],supplierImportAuditSha256=H((import_dir/'result.json').read_bytes()),rawNativeCplIsNotFactoryOrientationApproval=True,primaryDeliverable='Normal55x40CM4-size SINGLEBOARD; no custom panel',nativeSha256=NATIVE,boardMm=[55,40],boardsInGerbers=1,placements=265,selectedMpnPairs=53,sourceExportChecksPassed=19,all13GerberGeometryFilesByteEqualReviewedOriginal=True,allDrillToolAndCoordinateCommandsEqualOriginal=True,drillReadback=drill_receipts,all15ActualProductionZipMembersReadBackEqual=True,allBomCplReferencesMatch=True,allCplCoordinatesSidesAnglesMatchNative=True,pmicSameDeviceCarrierOnlyOverlay='TPS65217DRSLT/C544571',freshFourLaneQuickSimulationCompleted=True,originalSoftwareBuildChecksPassed=110,actualWireTransactionsCompared=50,firmwareCompressedSha256=im['compressedSha256'],firmwareRawSha256=h.hexdigest(),optionalPanelization='JLC normal panel tool/rails as needed for Standard service; routed/tab mode, no V-score through existing close-edge copper',customPanelRequired=False,physicalQualificationPassed=False,full600mAEachGuaranteeEstablished=False,normalPlacementPreviewApproved=False,stockReserved=False,builderContactUploadPaymentPerformed=False,files={p.name:dict(bytes=p.stat().st_size,sha256=H(p.read_bytes())) for p in sorted(out.iterdir()) if p.name in ('MS7210-CM4-55x40-gerbers.zip','BOM.csv','CPL.csv')},builderSha256=H(Path(__file__).read_bytes()))
(out/'readback.json').write_text(json.dumps(result,indent=2)+'\n');(HERE/'order-readiness.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
