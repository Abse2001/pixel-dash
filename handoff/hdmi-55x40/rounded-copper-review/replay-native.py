#!/usr/bin/env python3
"""Fresh real connectivity replay; retain compact provenance instead of duplicate full copper dumps."""
import pathlib,json,tempfile,shutil,subprocess,os,sys,hashlib,argparse
p=argparse.ArgumentParser();p.add_argument('module',type=pathlib.Path);p.add_argument('native',type=pathlib.Path);p.add_argument('bound_module',type=pathlib.Path);p.add_argument('output',type=pathlib.Path);p.add_argument('--expected-native-sha256',required=True);a=p.parse_args();sha=lambda b:hashlib.sha256(b).hexdigest();rawsha=sha(a.native.read_bytes());assert rawsha==a.expected_native_sha256
with tempfile.TemporaryDirectory(prefix='hdmi-radius-native-') as t:
 t=pathlib.Path(t);tools=['check-rendered-connectivity.py','check-locked-routing-feasibility.py','native_pad_geometry.py'];hashes={}
 for name in tools:shutil.copyfile(a.module/name,t/name);hashes[name]=sha((t/name).read_bytes())
 for name in ['plan.json','routes.json','pours.json']:shutil.copyfile(a.bound_module/name,t/name)
 for name in ['ddr','frozen-inputs']:(t/name).symlink_to((a.bound_module/name).resolve(),target_is_directory=True)
 out=t/'report.json';env=dict(os.environ,FEASIBILITY_CIRCUIT=str(a.native.resolve()),EXACT_REPORT=str(out));z=subprocess.run([sys.executable,str(t/'check-rendered-connectivity.py')],env=env,capture_output=True,text=True);assert out.exists(),z.stdout+z.stderr;r=json.loads(out.read_bytes());assert r['circuitSha256']==rawsha and r['padGeometrySha256']==hashes['native_pad_geometry.py'];assert z.returncode==(0 if r['pass_'] else 1)
 summary=dict(scope=__doc__,nativeSha256=rawsha,toolSha256=hashes,boundInputSha256=r['inputsSha256'],completeGeneratedReportSha256=sha(out.read_bytes()),exitCode=z.returncode,netCount=r['netCount'],disconnectedNetCount=len(r['disconnectedNets']),shortContactCount=len(r['shorts']),nativeConnectivityPassed=r['pass_'],sourceBindingRequired=True,fullGeneratedReportRetained=False,allSourcePlacementBodyDfmAndCamPassed=False,physicalQualification=False,manufacturingApproval=False)
 a.output.write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary))
