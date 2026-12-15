#!/usr/bin/env python3
"""Inventory evidence completeness; never grant electrical or manufacturing approval."""
import argparse, hashlib, json, pathlib, re
p = argparse.ArgumentParser(description=__doc__)
p.add_argument('record', type=pathlib.Path)
a = p.parse_args()
d = json.loads(a.record.read_text())
missing = []
receiver_fields = ('vihMinV', 'vilMaxV', 'absoluteMinimumV', 'absoluteMaximumV',
                   'poweredClampCurrentLimitA', 'unpoweredClampCurrentLimitA',
                   'setupMinimumS', 'holdMinimumS', 'inputAdmittanceSource')
coverage_fields = ('1.8V', '3.3VWithExternalClamp', 'coldHotAndSupplyCorners', 'productionGuaranteedLimits')
capture_fields = ('sha256', 'file', 'boardSerial', 'supplyVoltageV', 'temperatureC',
                  'fittedTermination', 'probeCalibrationAndLoading', 'localReceiverGround',
                  'pin51Waveform', 'lcdDataTimingRelativeToPclk', 'localDvddCorrelatedSwitching',
                  'poweredAndUnpoweredClampMeasurements', 'measurementUncertainty', 'guaranteedLimitComparison')
thermal_fields = ('sha256', 'file', 'regulatorFittedPart', 'boardSerial', 'ambientC',
                  'inputVoltageV', 'outputVoltageV', 'loadCurrentA', 'steadyStateCriterion',
                  'junctionTemperatureMethodAndUncertainty', 'junctionLimitSource',
                  'enclosureAndAirflow', 'transientDroopCapture', 'cornerCoverage', 'limitComparison')
def filled(value):
    return value is not None and value != '' and value != [] and value != {}
def digest(value):
    return isinstance(value, str) and re.fullmatch(r'[0-9a-fA-F]{64}', value) is not None
for field in ('boardNativeSha256', 'assemblyVariant', 'boardSerial', 'receiverGuaranteedLimitsSource'):
    if not d.get(field): missing.append(field)
if not digest(d.get('boardNativeSha256')): missing.append('boardNativeSha256 invalid')
if d.get('assemblyVariant') not in ('1.8V', '3.3V'): missing.append('assemblyVariant invalid')
for field in receiver_fields:
    if not isinstance(d.get('receiverLimits'), dict) or not filled(d['receiverLimits'].get(field)):
        missing.append('receiverLimits.' + field)
for field in coverage_fields:
    if not isinstance(d.get('coverage'), dict) or d['coverage'].get(field) is not True:
        missing.append('coverage.' + field)
for collection, fields in [('captureRecords', capture_fields), ('thermalRecords', thermal_fields)]:
    records = d.get(collection, [])
    if not isinstance(records, list) or not records:
        missing.append(collection); continue
    for i, record in enumerate(records):
        if not isinstance(record, dict):
            missing.append(f'{collection}[{i}] invalid'); continue
        for field in fields:
            if not filled(record.get(field)): missing.append(f'{collection}[{i}].{field}')
        if not digest(record.get('sha256')): missing.append(f'{collection}[{i}].sha256 invalid')
        if record.get('file'):
            path = a.record.parent / record['file']
            if not path.is_file(): missing.append(f'{collection}[{i}].file unavailable')
            elif hashlib.sha256(path.read_bytes()).hexdigest() != record.get('sha256'):
                missing.append(f'{collection}[{i}].sha256 mismatch')
print(json.dumps(dict(evidenceComplete=not missing, missing=missing,
                     manufacturingApproval=False,
                     scope='Completeness and file integrity only. Engineering review must assess recorded limits, uncertainty and corner coverage.'), indent=2))
raise SystemExit(1 if missing else 0)
