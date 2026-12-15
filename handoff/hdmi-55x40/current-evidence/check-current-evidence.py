#!/usr/bin/env python3
"""Check a reviewed current evidence inventory; never grant manufacturing approval."""
import argparse,hashlib,json,math,re
from pathlib import Path
# The fixed reviewed artifact IDs/digests are in this tool's separately pinned contract.
# Changing the contract is a reviewed revision, never inferred from a supplied manifest.
ROOT=Path(__file__).resolve().parents[3]
CONTRACT=Path(__file__).with_name('reviewed-contract.json')
CONTRACT_SHA256='54bd1e049bf7e8d95f69ceaddd04b1330d03997cdfda9eea49be944278e0b3ac'
NATIVE='957df71c175f9c67d2dd97b512df4e80b8bfc953c6a9f40359ce383131d4fbd8'
FITTED={'1.8':'850e9f8cc33b0cdf3b561b5e075b5fe397d9cb824be2870e47b9d67b235aee33','3.3':'5f0dbdccd268ae7019fff969cc395c500adc8f9d9bc7bdc8e57471a0b83cc53e'}
# Schema requirements cannot be removed by editing a manifest's field lists.
EXTERNAL={
 'guaranteed-receiver-limits':('manufacturer-guaranteed',{'vihMinV':float,'vilMaxV':float,'inputAdmittanceModel':str,'poweredClampLimitA':float,'unpoweredClampLimitA':float,'setupMinS':float,'holdMinS':float,'supplyAndTemperatureCorners':str}),
 'calibrated-four-channel-hdmi':('calibrated-analysis',{'channelResults':dict,'referenceValidation':str,'frequencySupportHz':list,'receiverSettlingCriterion':str,'residualCriterionDb':float}),
 'mounted-pclk-1.8':('measurement',{'pin51Waveform':str,'localGroundReference':str,'localDvdd':str,'timingRelativeToPclk':str,'fittedTerminationOhm':dict,'probeLoadingAndUncertainty':str,'limitComparison':str}),
 'mounted-pclk-3.3':('measurement',{'pin51Waveform':str,'localGroundReference':str,'localDvdd':str,'timingRelativeToPclk':str,'fittedTerminationOhm':dict,'probeLoadingAndUncertainty':str,'poweredUnpoweredClamp':str,'limitComparison':str}),
 'mounted-thermal-1.8':('measurement',{'fittedRegulator':str,'ambientC':float,'loadCurrentA':float,'junctionTemperatureC':float,'junctionLimitC':float,'temperatureUncertaintyC':float,'enclosureAndAirflow':str,'transientDroopCapture':str,'cornerAndLimitComparison':str}),
 'mounted-thermal-3.3':('measurement',{'fittedRegulator':str,'ambientC':float,'loadCurrentA':float,'junctionTemperatureC':float,'junctionLimitC':float,'temperatureUncertaintyC':float,'enclosureAndAirflow':str,'transientDroopCapture':str,'cornerAndLimitComparison':str}),
 'hardware-boot-ddr-stress':('measurement',{'imageSha256':str,'bootLog':str,'ddrPhyCalibration':str,'stressDurationS':float,'clockModePhaseReadback':str,'failureReview':str}),
 'full-native-ddr-electrical':('calibrated-analysis',{'allSignalViasBound':bool,'referenceAndPackageCorners':str,'timingAndEyeLimits':str,'modelLimitationsReview':str}),
 'assembly-bom-cpl-review':('engineering-review',{'bomSha256':str,'cplSha256':str,'exactSupplierCodesComplete':bool,'orientationLibraryAndZeroAngle':str,'populationReview':str,'sourcingObservationUtc':str})}
def digest(b):return hashlib.sha256(b).hexdigest()
def read_json(p):return json.loads(p.read_bytes())
def local_file(value):
 if not isinstance(value,str) or not value:raise ValueError('Missing file path')
 p=(ROOT/value).resolve()
 if not p.is_relative_to(ROOT) or not p.is_file():raise ValueError('Unavailable or outside-repository file: '+value)
 return p
def typed(value,typ):
 if typ is float:return isinstance(value,(int,float)) and not isinstance(value,bool) and math.isfinite(value)
 if typ is bool:return type(value) is bool
 return isinstance(value,typ) and bool(value)
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('manifest',type=Path);a=p.parse_args();errors=[];missing=[];valid_external=[]
 contract_bytes=CONTRACT.read_bytes()
 if digest(contract_bytes)!=CONTRACT_SHA256:raise ValueError('Reviewed contract digest mismatch')
 contract=json.loads(contract_bytes);manifest=read_json(a.manifest)
 if manifest.get('schemaVersion')!=1 or manifest.get('nativeSha256')!=NATIVE or manifest.get('fittedNativeSha256')!=FITTED:errors.append('Manifest revision identity mismatch')
 files=manifest.get('artifacts');expected=contract['artifacts']
 if not isinstance(files,dict) or set(files)!=set(expected):errors.append('Reviewed artifact IDs missing/added')
 for ident,want in expected.items():
  try:
   got=files.get(ident,{}) if isinstance(files,dict) else {}
   if got!=want:raise ValueError('Artifact contract changed')
   if digest(local_file(got['path']).read_bytes())!=want['sha256']:raise ValueError('Artifact bytes changed')
  except (ValueError,OSError,KeyError) as exc:errors.append(ident+': '+str(exc))
 try:
  bsp=read_json(local_file(expected['bsp']['path']))
  for name,want in bsp['sourceFilesSha256'].items():
   if digest(local_file('software/am3354-cm4/'+name).read_bytes())!=want:errors.append('Canonical BSP source mismatch: '+name)
 except (ValueError,KeyError,OSError) as exc:errors.append('Canonical BSP source binding: '+str(exc))
 records=manifest.get('externalRecords',{})
 if not isinstance(records,dict) or set(records)-set(EXTERNAL):errors.append('Invalid external record IDs');records={}
 for ident,(kind,fields) in EXTERNAL.items():
  if not records.get(ident):missing.append(ident);continue
  try:
   record=read_json(local_file(records[ident]))
   if record.get('schemaVersion')!=1 or record.get('evidenceClass')!=ident or record.get('evidenceKind')!=kind:raise ValueError('External schema identity mismatch')
   if record.get('nativeSha256')!=NATIVE or record.get('fittedNativeSha256')!=FITTED:raise ValueError('External geometry identity mismatch')
   for field in ['responsibleEngineer','sourceOrInstrument','uncertaintyAndCornerReview','observedUtc']:
    if not typed(record.get(field),str):raise ValueError('Missing provenance: '+field)
   result=record.get('results',{})
   if not isinstance(result,dict) or any(not typed(result.get(k),typ) for k,typ in fields.items()):raise ValueError('Required typed results missing')
   if ident=='calibrated-four-channel-hdmi' and set(result['channelResults'])!={'TX0','TX1','TX2','CLK'}:raise ValueError('Four channel results required')
   if ident=='hardware-boot-ddr-stress' and result['imageSha256']!=expected['image']['sha256']:raise ValueError('Hardware record uses a different canonical image')
   if ident=='full-native-ddr-electrical' and result['allSignalViasBound'] is not True:raise ValueError('Full native signal-via binding missing')
   if ident=='assembly-bom-cpl-review' and result['exactSupplierCodesComplete'] is not True:raise ValueError('Supplier codes incomplete')
   raw=record.get('rawEvidenceFiles')
   if not isinstance(raw,list) or not raw:raise ValueError('Actual raw/source evidence references required')
   for item in raw:
    if not isinstance(item,dict) or not re.fullmatch('[0-9a-f]{64}',str(item.get('sha256',''))):raise ValueError('Invalid raw evidence digest')
    if digest(local_file(item.get('path')).read_bytes())!=item['sha256']:raise ValueError('Raw/source evidence integrity mismatch')
   valid_external.append(ident)
  except (ValueError,TypeError,KeyError,OSError) as exc:errors.append(ident+': '+str(exc))
 complete=not errors and not missing
 print(json.dumps({'artifactAndRequiredSchemaIntegrityComplete':complete,'artifactErrors':errors,'missingRequiredEvidenceClasses':missing,'externallyProvidedSchemaValidated':valid_external,'manufacturingApproval':False,'engineeringReviewRequired':True,'scope':'Pinned artifact integrity and mandatory external provenance/schema inventory only. Cannot establish that a measurement occurred, validate its engineering conclusions, or authorize manufacturing. Legacy gates unchanged.'},indent=2))
 return 0 if complete else 1
if __name__=='__main__':
 try:raise SystemExit(main())
 except (ValueError,OSError,TypeError,json.JSONDecodeError) as exc:
  print(json.dumps({'artifactAndRequiredSchemaIntegrityComplete':False,'error':str(exc),'manufacturingApproval':False,'engineeringReviewRequired':True},indent=2));raise SystemExit(1)
