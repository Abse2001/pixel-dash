#!/usr/bin/env python3
"""Validate the optional customer-panel first-prototype packet and frozen engineering evidence.
Does not replace check-panel.py or simulate hardware. No network/order action.
"""
from pathlib import Path
import csv,gzip,hashlib,json,lzma,zipfile
HERE=Path(__file__).resolve().parent;HAND=HERE.parent
H=lambda b:hashlib.sha256(b).hexdigest()
NATIVE='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6'
evidence={}
def read(path):
    data=path.read_bytes();evidence[str(path.relative_to(HAND))]=H(data);return json.loads(data)
def manifest_check(root,name):
    m=read(root/name)
    entries=m['files'] if 'files'in m else [dict(file=k,sha256=v['sha256'] if isinstance(v,dict) else v) for k,v in m.items()]
    for e in entries:
        p=Path(e['file']);assert not p.is_absolute() and '..'not in p.parts
        data=(root/p).read_bytes();assert H(data)==e['sha256'],str(root/p)
        if 'bytes'in e:assert len(data)==e['bytes']
for stream,m in [('parts','SHA256-MANIFEST.json'),('process','manifest.json'),('si-final','manifest.json')]:manifest_check(HERE/'evidence'/stream,m)
idx=read(HAND/'original-ms-order-packet/file-index.json');assert idx['nativeSha256']==NATIVE
for e in idx['files']:
    b=(HAND/e['relativeToHandoff']).read_bytes();assert H(b)==e['sha256'] and len(b)==e['bytes']
fab=read(HAND/'ms-connector-paste/actual-export-4f2e/native-fabrication-check.json')
assert fab['nativeSha256']==NATIVE and fab['fabricationArtworkChecksPassed'] and len(fab['checks'])==19 and all(r['passed'] for r in fab['checks'])
out=HERE/'generated';m=read(out/'manifest.json')
assert m['nativeSha256']==NATIVE and m['builderSha256']==H((HERE/'build-panel.py').read_bytes())
for n,e in m['files'].items():assert H((out/n).read_bytes())==e['sha256'] and (out/n).stat().st_size==e['bytes']
cam=read(out/'readback.json');archive=out/'module-panel-routed-gerbers.zip'
assert cam['passed'] and cam['nativeSha256']==NATIVE and cam['panelArchiveSha256']==H(archive.read_bytes())
assert cam['checkerSha256']==H((HERE/'check-panel.py').read_bytes())
assert len(cam['layers'])==14 and all(r['fourInverseTranslatedPrimitiveCountersEqual'] for r in cam['layers'])
assert cam['panelMm']==[136,106] and cam['minimumRoutedEdgeCu']['clearanceMm']>=.2
assert cam['placements']==1060 and cam['profileMaterialConnected']
with zipfile.ZipFile(archive) as z:
    assert len(z.namelist())==15 and not {'F_Fab.gbr','B_Fab.gbr'}&set(z.namelist())
    profile_h=H(z.read('Edge_Cuts.gbr'))
    assert not any(b'%SR' in z.read(n) for n in z.namelist() if n.endswith('.gbr'))
peer=read(HERE/'evidence/release/final-panel-profile-peer.json')
assert peer['edgeCutsSha256']==profile_h and peer['unitMaterialPreserved']
assert len(peer['outerChannels16Pass'])==16
overlay=read(HERE/'procurement-overlay.json');c=read(HERE/'evidence/parts/pmic-carrier-candidate.json')
proof=read(HERE/'evidence/parts/pmic-manufacturer-proof.json');controls=read(HERE/'evidence/parts/pmic-candidate-validation.json')
assert c['manufacturerProofSha256']==H((HERE/'evidence/parts/pmic-manufacturer-proof.json').read_bytes())
assert proof['sameDVariantSameRSL48'] and controls['passed'] and all(q['rejected'] for q in controls['controls'])
assert overlay['engineeringAdopted'] and overlay['nativeSha256']==NATIVE
assert (overlay['sourceMpn'],overlay['assemblyMpn'],overlay['assemblyLcsc'])==('TPS65217DRSLR','TPS65217DRSLT','C544571')
assert c['candidateLcscIdentity']['code']=='C544571' and c['freshPublicCandidate']['positiveExactQuantityEstablished']
assert c['sameDeviceFacts']['carrierQuantity']=={'DRSLR':2500,'DRSLT':250}
proc=read(HERE/'evidence/parts/procurement-readiness.json')
assert (proc['distinctMpnCodePairs'],proc['literalIdentityMatchCount'],proc['retainedPositiveCount'],proc['exactExternalPositiveZeroPairCount'])==(53,53,49,3)
assert proc['unresolvedExactPositiveMpns']==['TPS65217DRSLR']
si=read(HERE/'evidence/si-final/result.json')
assert si['nativeSha256']==NATIVE and si['exact57OriginalRecordsBindingPassed'] and si['allFourGeometryAndTimingScreensExecuted'] and si['fourActual2DNominalSlices10And5umExecuted']
assert len(si['rows'])==4 and not si['longFDTDLaunched'] and not si['boardModified']
wire=read(HERE/'evidence/software/actual-wire-test.json')
assert wire['passed'] and wire['writesCompared']==50 and wire['oldHighLowNegativeRejected'] and not wire['hardwareAccessed']
image=read(HAND/'ms108-wire-order/completed-image-receipt.json')
assert image['checksPassed']==110 and image['buildEntryExitCode']==0 and image['nativeHardwareContextSha256']==NATIVE
im=HAND/'ms108-wire-order'/image['imageFile'];assert H(im.read_bytes())==image['compressedSha256']
count=0;raw_sha=hashlib.sha256()
with lzma.open(im,'rb') as f:
    while b:=f.read(1048576):count+=len(b);raw_sha.update(b)
assert count==image['decompressedBytes'] and raw_sha.hexdigest()==image['decompressedSha256']
receipt=dict(engineeringPrototypeOrderFilesReady=True,scope='First protected engineering prototype, published-rule manufacturing selections and reviewed packet; not electrically qualified production or permission to buy',nativeSha256=NATIVE,panelArchiveSha256=H(archive.read_bytes()),panelArchiveBytes=archive.stat().st_size,panelMm=[136,106],boardsPerPanel=4,placementsPerPanel=1060,selectedMpnPairsPerUnit=53,originalExportChecksPassed=19,panelPhysicalCamReadbackFilesPassed=14,profileIndependentlyReviewed=True,exactUnitConductorCopiesPreserved=True,quickFourLaneSimulationRerun=True,softwareImageChecksOriginallyPassed=110,finalActualWireTransactionsCompared=50,firmwareCompressedSha256=image['compressedSha256'],firmwareRawSha256=raw_sha.hexdigest(),pmicCarrierOnlyAssemblyOverlayAdopted=True,publishedStandardDoubleSidedAnd80umProcessSelected=True,noVendorEmailApprovalGate=True,orderOrPaymentAuthorized=False,physicalHdmiClockPowerThermalDdrBootQualificationPassed=False,full600mAEachOutputGuaranteeEstablished=False,machineLibraryPreviewApproved=False,stockReservedOrGuaranteed=False,normalOrderFlow=['Exact build quantity and attrition/stock matching in normal sourcing/checkout','Normal placement and production-file preview against supplied pin1/A1/profile witnesses before accepting manufacture','MSL/incoming/paste/SPI/AOI/Xray/controlleddepaneling during the build'],firstHardwareChecklist='../original-ms-preorder-decision/README.md',inputEvidenceSha256=evidence,verifierSha256=H(Path(__file__).read_bytes()))
(HERE/'optional-panel-readiness.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps({k:v for k,v in receipt.items() if k!='inputEvidenceSha256'},indent=2))
