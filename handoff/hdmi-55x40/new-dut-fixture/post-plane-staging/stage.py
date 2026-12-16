#!/usr/bin/env python3
"""Stage the frozen pilot inputs without XML reconstruction, operator copy or solver execution."""
from pathlib import Path
import argparse,hashlib,json,gzip,os
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[3]
def digest(p):
 h=hashlib.sha256()
 with p.open('rb')as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
p=argparse.ArgumentParser();p.add_argument('--parent-ep-gzip',type=Path,required=True);p.add_argument('--operator',type=Path);p.add_argument('--model-only',action='store_true');p.add_argument('--output',type=Path,required=True);a=p.parse_args()
assert digest(HERE/'inputs.json')=='22699099c854c64dc7619f8d140568b50ff936376e84e240efc204102216e28e'
inputs=json.loads((HERE/'inputs.json').read_text());sources={}
for relative,sha in inputs.items():
 source=(ROOT/relative).resolve();assert source.is_relative_to(ROOT.resolve())and digest(source)==sha,relative;sources[relative]=source
assert (a.operator is None)==a.model_only,'Existing-operator mode requires --operator; model-only forbids it'
parent=a.parent_ep_gzip.resolve();operator=a.operator.resolve() if a.operator else None;assert digest(parent)=='339cc7def5aadf0f140b93128f9091ecb2aa39187bc2eefd47c31bead9238c8f','Wrong external EP parent'
if operator:assert digest(operator)=='e9aca56888ab7dfa009a5625a5864c8b5ea935b808942d572cace228395e7edf','Wrong admitted operator'
out=a.output.resolve();assert not out.exists(),'Use a fresh staging directory';out.mkdir(parents=True)
for n in ['tools','mesh','vip','model']:(out/n).mkdir()
base='handoff/hdmi-55x40/new-dut-fixture/';written=[];changes=[]
def copy(relative,target):
 src=sources[base+relative];dst=out/target;dst.write_bytes(src.read_bytes());assert digest(dst)==digest(src);written.append({'path':target,'source':base+relative,'sha256':digest(dst)})
def recipe(relative,target,updates):
 src=sources[base+relative];before=json.loads(src.read_text());after=dict(before);after.update(updates);assert {k:v for k,v in before.items()if k not in updates}=={k:v for k,v in after.items()if k not in updates}
 dst=out/target;dst.write_text(json.dumps(after,indent=2)+'\n');changes.append({'path':target,'originalSha256':digest(src),'stagedSha256':digest(dst),'onlyPathFieldsChanged':list(updates)})
for n in ['measurement_deck.py','manufacturing_deck.py','deck_recipe.py']:copy('baseband-post-plane/'+n,'tools/'+n)
copy('post-plane-native-admission/receipt.json','model/receipt.json')
if a.model_only:
 copy('memfd-operator-io/preprocess-post-plane-memfd-v3.py','tools/preprocess-post-plane-memfd-v3.py')
 copy('post-plane-native-admission/audit-post-plane-topology.py','tools/audit-post-plane-topology.py')
 src=sources['handoff/hdmi-55x40/memfd-supervisor-independent-review/decode-operator.py'];(out/'tools/decode-operator.py').write_bytes(src.read_bytes())
else:
 copy('post-plane-native-admission/run-post-throughput-detached.py','tools/run-post-throughput-detached.py')
 copy('post-plane-native-admission/operator-parity.json','model/operator-parity.json')
 copy('post-plane-native-admission/throughput-admission.json','admission.json')
if not a.model_only:
 compressed=sources[base+'post-plane-native-admission/pec-topology.json.gz'];(out/'model/pec-topology.json').write_bytes(gzip.decompress(compressed.read_bytes()))
 admission=json.loads((out/'admission.json').read_text());assert digest(out/'model/pec-topology.json')==admission['topologyReceiptSha256'];assert digest(out/'admission.json')=='087ba1f6afd8a4e1c15aa85d7622126a8348ca83fddeed281d2c75c742f7175d'
recipe('common-whole-board/mesh-repair1/deck.recipe.json','mesh/deck.recipe.json',{'baseCompressedDeckPath':str(parent)})
contract=sources[base+'vip699-process-model/process.contract.json'];os.symlink(contract,out/'vip/process.contract.json')
recipe('vip699-process-model/manufacturing.recipe.json','vip/manufacturing.recipe.json',{'baseMeshModelDirectory':str(out/'mesh'),'processContractPath':str(out/'vip/process.contract.json')})
recipe('post-plane-native-admission/measurement.recipe.json','model/measurement.recipe.json',{'baseModelDirectory':str(out/'vip')})
if operator:os.symlink(operator,out/'model/operator_dump.vtr')
# Import only the pure loader modules; do not call load_deck (169MB XML) or import the executing runner.
import sys,importlib
sys.path.insert(0,str(out/'tools'))
for name in ['deck_recipe','manufacturing_deck','measurement_deck']:importlib.import_module(name)
record={'staged':True,'copiedFiles':written,'pathOnlyRecipeChanges':changes,'externalEP':{'path':str(parent),'sha256':digest(parent)},'externalOperator':{'path':str(operator),'sha256':digest(operator)} if operator else None,'committedProcessContractSymlink':str(contract),'topologyGzipRestored':not a.model_only,'loaderImportsPassed':True,'fullXmlReconstructed':False,'solverOrRunnerExecuted':False,'gitOnlyModelRebuildClaimed':False,'nativeOrFirmwareChanged':False,'runtimeConstraint':'Frozen runner still requires the pinned native runtime/AABB installation at its documented /workspace paths. This stager does not install binaries or launch any process.','admissionSha256':digest(out/'admission.json') if not a.model_only else None,'informationalOldPeerPathNotDereferencedByRunner':not a.model_only,'modelOnly':a.model_only,'operatorOrRunAdmissionClaimed':False if a.model_only else 'Frozen existing operator only'}
(out/'staging-receipt.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps({'staged':str(out),'loaderImportsPassed':True,'fullXmlReconstructed':False,'solverExecuted':False}))
