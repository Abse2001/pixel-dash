#!/usr/bin/env python3
"""Compare existing stock-model functions on approved and isolated native-wire inputs."""
import argparse,hashlib,importlib.util,json,os,pathlib
p=argparse.ArgumentParser(description=__doc__);p.add_argument('analysis_directory',type=pathlib.Path);a=p.parse_args();root=pathlib.Path(__file__).resolve().parents[3];os.environ['DDR_STACKUP']='JLC06101H-3313'
def load(n,f):
 s=importlib.util.spec_from_file_location(n,f);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
old=load('approved_ddr_model',root/'source/pipeline/module/si/ddr_si3.py');new=load('native_wire_ddr_model',a.analysis_directory/'si/ddr_si3.py');receipt=json.loads((a.analysis_directory/'input-receipt.json').read_bytes())
assert hashlib.sha256((a.analysis_directory/'ddr/ddr-cpu-ram.routed.json').read_bytes()).hexdigest()==receipt['analysisRouteSha256']
rows={}
for net in old.routes:
 x=old.cells_of_cached(net);y=new.cells_of_cached(net);t0=old.flight(net,'3313','JLC06101H-3313');t1=new.flight(net,'3313','JLC06101H-3313');rows[net]=dict(approvedFlightPs=t0*1e12,nativeWireProjectionFlightPs=t1*1e12,deltaFlightPs=(t1-t0)*1e12,approvedCellCount=len(x[0]),nativeWireCellCount=len(y[0]),cellKindsAndGapBinsIdentical=x[0]==y[0],viaIndicesIdentical=x[1]==y[1],approvedLengthByLayerMm=x[2],nativeWireLengthByLayerMm=y[2])
print(json.dumps(dict(scope='Existing stock analytical functions on separately bound wire projections, not final native via/reference/physical qualification',analysisRouteSha256=receipt['analysisRouteSha256'],stackup='JLC06101H-3313',perNet=rows,cellSequenceChangedNets=[k for k,v in rows.items() if not v['cellKindsAndGapBinsIdentical'] or not v['viaIndicesIdentical']],complianceEstablished=False),indent=2))
