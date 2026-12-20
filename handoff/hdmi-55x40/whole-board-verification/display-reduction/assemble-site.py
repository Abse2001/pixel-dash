"""Assemble exact validated source bytes for the public whole-board report.

This performs no electrical solves and supplies no missing interface pass.
"""
from pathlib import Path
import argparse,copy,hashlib,json,shutil

p=argparse.ArgumentParser();p.add_argument('--template',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--semantic',type=Path,required=True);a=p.parse_args()
root=Path('/workspace');si=root/'hdmi-wholeboard-si';generated=root/'hdmi-wholeboard-report/generated';web=a.out
SHA='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6'
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
J=lambda p:json.loads(p.read_bytes())
semantic=J(a.semantic);assert semantic['passed'] is True,'Corrected cases not independently admitted'
assert semantic['sourceFinalIndexSha256']==H(si/'repaired-finalcase-index.json'),'Semantic admission belongs to another case revision'
assert semantic['bridgeSha256']==H(si/'repaired-wholeboard-site-bridge.json'),'Semantic admission belongs to another bridge revision'
shutil.copytree(a.template,web,dirs_exist_ok=True)
(web/'downloads').mkdir(exist_ok=True)
def stage(src,name):
 dst=web/'downloads'/name;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst);assert H(src)==H(dst);return 'downloads/'+name,H(dst)
def bind(groups,base,prefix):
 for g in groups:
  src=base/g['source'];assert H(src)==g['sourceSha256'],g['id'];g['source'],g['sourceSha256']=stage(src,prefix+g['source'])
 return groups
base=J(web/'data/coverage.json');assert base['nativeSha256']==SHA
retained=[g for g in base['coverage'] if g['id'].startswith('retained-HDMI-')];assert len(retained)==4
new=J(generated/'si-eye-bridge.json');assert new['nativeSha256']==SHA and len(new['cases'])==528
receipt=J(generated/'channel-eye-reduction.json');assert receipt['eyesEstimated']==528 and len(receipt['rows'])==528
assert receipt['full1psComparison']['maximumHeightErrorPercentFinal']<=2 and receipt['full1psComparison']['maximumAbsoluteWidthDifferenceUI']<=.01,'Review sampling discrepancy before publication'
rateReceipt=J(generated/'ddr-rate-reduction.json');assert rateReceipt['newChannelSolves']==0 and rateReceipt['derivedCaseRatePoints']==1218
assert rateReceipt['maximumObservedHeightErrorPercentFinal']<=2 and rateReceipt['maximumObservedWidthDifferenceUI']<=.01,'Review rate-reduction sampling discrepancy'
stage(generated/'channel-eye-reduction.json','channel-eye-reduction.json')
stage(generated/'ddr-rate-reduction.json','ddr-rate-reduction.json')
shutil.copyfile(generated/'ddr-rate-study.json',web/'data/ddr-rate-study.json')
stage(a.semantic,'repaired-final-admission.json')
stage(root/'hdmi-wholeboard-review/native-contact-geometry-peer.json','native-contact-geometry-peer.json')
stage(root/'hdmi-wholeboard-report/board-identity-recheck.json','board-identity-recheck.json')
shutil.copytree(generated/'eyes',web/'data/eyes',dirs_exist_ok=True)
groups=copy.deepcopy(retained+new['coverage'])
power=J(root/'hdmi-wholeboard-power/public-bridge.json');groups+=bind(copy.deepcopy(power['coverage']),root/'hdmi-wholeboard-power','power/')
for name in ['control-bridge.json','reference-bridge.json']:
 for g in J(root/'hdmi-wholeboard-inventory'/name)['coverage']:
  src=root/'hdmi-wholeboard-inventory'/Path(g['source']).name;assert H(src)==g['sourceSha256'];g['source'],g['sourceSha256']=stage(src,src.name);groups.append(g)
coupling=J(root/'hdmi-wholeboard-coupling/public-bridge.json');groups+=bind(copy.deepcopy(coupling['coverage']),root/'hdmi-wholeboard-coupling','coupling/')
spice=J(si/'strict-repaired-spice/results.json');assert len(spice)==4 and all(c['exitCode']==0 and c['finiteMonotonicFullSupport'] and c['normalTransientMarker'] for c in spice)
spicePeer=J(root/'hdmi-wholeboard-review/strict-spice-peer.json');assert spicePeer['passed'] and spicePeer['all4NormalExitAndNativeFullSupportIndependentlyChecked']
stage(root/'hdmi-wholeboard-review/strict-spice-peer.json','strict-spice-peer.json')
spiceUrl,spiceSha=stage(si/'strict-repaired-spice/results.json','strict-spice-results.json')
groups.append({'id':'wholeboard-independent-spice','label':'Independent circuit comparisons: DDR / SD / USB / RGB','kind':'independent-circuit','status':'complete','scope':'Four freshly executed ngspice comparisons, actual finite native full-time support and exit status retained. Maximum step difference 9.60 mV. Different circuit engine shares geometry and generic I/O assumptions; no device/protocol or physical pass.','source':spiceUrl,'sourceSha256':spiceSha,'caseCount':4,'caseIds':[],'linkCount':4,'netNames':[],'limits':['2 ps RLC ladder approximation and Nyquist loss reference; ideal returns and assumed pins remain shared.']})
accounting=J(si/'repaired-all206-coverage-accounting.json');assert len(accounting['rows'])==206 and accounting['all206AssignedExactlyOnce']
accounting['presentationScope']='206 is inventory, not 206 protocol passes. GND, oscillator, switch/feedback and reset/gate sequencing remain explicitly outside the channel model.'
accountingFile=web/'downloads/all206-coverage-accounting.json';accountingFile.write_text(json.dumps(accounting,separators=(',',':'))+'\n');accountUrl='downloads/all206-coverage-accounting.json';accountSha=H(accountingFile)
remaining=[('crystal-oscillator','Crystal oscillator / start-up'),('regulator-switch-feedback','Regulator switch / feedback dynamics'),('reset-status-enable-auxiliary','Reset, enable and auxiliary pin behavior')]
for group,label in remaining:
 rows=[r for r in accounting['rows'] if r['group']==group]
 groups.append({'id':group,'label':label,'kind':'unmodeled','status':'not-modeled','scope':rows[0]['scope'],'source':accountUrl,'sourceSha256':accountSha,'caseIds':[],'caseCount':0,'linkCount':len(rows),'netNames':[r['net'] for r in rows],'limits':['Exact connectivity and fitted inventory are accounted; no oscillation, nonlinear sequencing, compensation or physical functionality is inferred.']})
inventoryurl,inventorysha=stage(root/'hdmi-wholeboard-inventory/inventory-peer.json','inventory-peer.json')
for name in ['population.json','net-endpoints.json','primary-facts.json']:
 src=root/'hdmi-baseline/handoff/hdmi-55x40/whole-board-verification/controls'/name
 stage(src,name)
coverage={'nativeSha256':SHA,'coverage':groups,'cases':new['cases'],'inventory':{'auditedNetCount':206,'fittedComponentCount':265,'source':inventoryurl,'sourceSha256':inventorysha,'coverageAccountingSource':accountUrl,'coverageAccountingSha256':accountSha},'developmentOnly':False,'scope':'Source-bound original routed MS7210 whole-board engineering screen. Channel models, static sensitivities and firmware checks are distinct; hardware and protocol qualification remain open.','counts':{'newDistinctChannelScenarios':528,'retainedHDMIScenarios':12,'newStaticControlBiasCases':96,'couplingSensitivityRows':393,'fittedPowerRails':17,'firmwareChecks':110,'inventoryNets':206,'newIndependentCircuitComparisons':4,'derivedDDRCaseRatePoints':1218,'derivedDDRPlottedWorstPoints':42},'physicalQualified':False}
assert len({g['id'] for g in groups})==len(groups)
(web/'data/coverage.json').write_text(json.dumps(coverage,separators=(',',':'),allow_nan=False)+'\n')
report={'nativeSha256':SHA,'board':'Original routed 55 x 40 mm AM3354 + DDR3L / MS7210','counts':coverage['counts'],'all206InventoriedNotAll206ProtocolPassed':True,'countsAreDistinctEvidenceScopesNotAdditivePasses':True,'eyeMethod':receipt['limitations'],'kernelSamplingReview':receipt['full1psComparison'],'sourceBindings':{'coverage':{'url':'data/coverage.json','sha256':H(web/'data/coverage.json')},'semanticAdmission':{'url':'downloads/repaired-final-admission.json','sha256':H(a.semantic)},'contactGeometryPeer':{'url':'downloads/native-contact-geometry-peer.json','sha256':H(root/'hdmi-wholeboard-review/native-contact-geometry-peer.json')},'freshSpiceComparisons':{'url':spiceUrl,'sha256':spiceSha},'freshSpicePeer':{'url':'downloads/strict-spice-peer.json','sha256':H(root/'hdmi-wholeboard-review/strict-spice-peer.json')},'sourceEyeReduction':{'url':'downloads/channel-eye-reduction.json','sha256':H(generated/'channel-eye-reduction.json')}},'modelRepair':'Initial 528 runs held after 66 confirmed zero-output source/probe disconnections. The AC-aware review also confirmed 18 missing modeled branches and cleared three legitimate series-RC branch flags. Actual native copper junctions and signal pours restored in extraction; every changed circuit rerun. No PCB copper changed.','explicitlyNotEstablished':['Measured chip/cable HDMI eye or BER and receiver compliance','DDR training, setup/hold closure and hardware memory stress','Mounted MS7210 PCLK/pin51 timing and input thresholds','Regulated feedback transient response, actual thermal and input-current sharing','Crystal startup, nonlinear reset/enable timing, real SSO/PDN/return geometry','Hardware boot and workload operation'],'physicalQualified':False,'readyToOrderDeclaredByThisReport':False,'filesAndRotationUnchanged':True}
(web/'downloads/wholeboard-report.json').write_text(json.dumps(report,indent=2)+'\n')
manifest={'nativeSha256':SHA,'counts':coverage['counts'],'files':{str(p.relative_to(web)):{'bytes':p.stat().st_size,'sha256':H(p)} for p in sorted(web.rglob('*')) if p.is_file() and p.name!='site-build-manifest.json'},'physicalQualified':False}
(web/'site-build-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print(json.dumps({'groups':len(groups),'channelGroups':sum(g['kind']=='channel' for g in groups),'newCases':len(new['cases']),'files':len(manifest['files']),'bytes':sum(f['bytes'] for f in manifest['files'].values()),'coverageSha256':H(web/'data/coverage.json')}))
