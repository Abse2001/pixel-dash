#!/usr/bin/env python3
"""Stage only committed stdlib loader chain + declared pinned EP gzip; never EM."""
import argparse,pathlib,json,hashlib,shutil,subprocess,sys
p=argparse.ArgumentParser();p.add_argument('--parent-gzip',type=pathlib.Path,required=True);p.add_argument('--stage',type=pathlib.Path,required=True);p.add_argument('--proof',type=pathlib.Path,required=True);a=p.parse_args();P=pathlib.Path(__file__).resolve().parent.parent;H=lambda b:hashlib.sha256(b).hexdigest();assert not a.stage.exists();assert shutil.disk_usage(a.stage.parent).free>2*2**30+60*2**20;parent=a.parent_gzip.read_bytes();assert H(parent)=='339cc7def5aadf0f140b93128f9091ecb2aa39187bc2eefd47c31bead9238c8f';a.stage.mkdir();stage=a.stage.resolve();modules=stage/'modules';base=stage/'base';mesh=stage/'mesh';model=stage/'model';run=stage/'run'
for d in [modules,base,mesh,model,run]:d.mkdir()
(base/'deck.xml.gz').write_bytes(parent);assert (base/'deck.xml.gz').read_bytes()==parent
manifest=json.loads((P/'manifest.json').read_text());moduleHashes={}
for name in ['deck_recipe.py','manufacturing_deck.py','runtime_deck.py']:
 b=(P/name).read_bytes();assert H(b)==manifest[name];(modules/name).write_bytes(b);moduleHashes[name]=H(b)
contract=(P/'process.contract.json').read_bytes();assert H(contract)=='c41d85e505cd2788603be3224206374491d95a27f79a80c4d55db60082162404';(model/'process.contract.json').write_bytes(contract)
recipes=[(P.parent/'common-whole-board/mesh-repair1/deck.recipe.json',mesh/'deck.recipe.json',{'baseCompressedDeckPath':str(base/'deck.xml.gz')}),(P/'manufacturing.recipe.json',model/'manufacturing.recipe.json',{'baseMeshModelDirectory':str(mesh),'processContractPath':str(model/'process.contract.json')}),(P/'active-forward-input/runtime.recipe.json',run/'runtime.recipe.json',{'modelDirectory':str(model)})];relocations=[]
for old,new,changes in recipes:
 b=old.read_bytes();original=json.loads(b);q=dict(original);q.update(changes);assert {k:v for k,v in q.items() if k not in changes}=={k:v for k,v in original.items() if k not in changes};new.write_text(json.dumps(q,indent=2)+'\n');relocations.append({'sourceRepositoryPath':str(old.relative_to(P.parents[3])),'originalRecipeSha256':H(b),'stagedRecipeSha256':H(new.read_bytes()),'onlyChangedKeys':sorted(changes),'oldValues':{k:original[k] for k in changes},'newValues':changes})
child=stage/'check-isolated.py';child.write_text('''import sys,pathlib,hashlib,json,resource
resource.setrlimit(resource.RLIMIT_AS,(3*2**30,3*2**30))
s=pathlib.Path(__file__).parent;sys.path.insert(0,str(s/'modules'));opened=[]
def hook(event,args):
 if event=='open' and isinstance(args[0],str):opened.append(args[0])
sys.addaudithook(hook)
import deck_recipe,manufacturing_deck,runtime_deck
H=lambda b:hashlib.sha256(b).hexdigest();model=manufacturing_deck.load_deck(s/'model');assert H(model)=='28a4d36e98362e7ab5bacf34033a7fd869188814992860e30410d420707bfef8';run=runtime_deck.load_deck(s/'run');assert H(run)=='348a1c5ca1a305332f9acfba3833751db6413b53a2eb327ef64a6e63b2fa99de';assert run==model.replace(b'NumberOfTimesteps="1"',b'NumberOfTimesteps="95934"',1)
paths={m.__name__:str(pathlib.Path(m.__file__).resolve()) for m in [deck_recipe,manufacturing_deck,runtime_deck]};assert all(pathlib.Path(v).is_relative_to(s/'modules') for v in paths.values());outside=[v for v in opened if v.startswith('/workspace/') and not pathlib.Path(v).resolve().is_relative_to(s)];assert not outside,outside
print(json.dumps({'passed':True,'modelDeckSha256':H(model),'runDeckSha256':H(run),'actualImports':paths,'externalWorkspaceReadPaths':outside,'allModelDataReadsInsideFreshStage':True,'isolatedPythonFlag':True,'noSolverLaunched':True,'peakRssBytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024}))
''');result=subprocess.run([sys.executable,'-I','-B',str(child)],capture_output=True,text=True,check=True);fresh=json.loads(result.stdout.strip().splitlines()[-1]);out={'passed':True,'scope':'Fresh committed stdlib loader chain with explicit retained parentEP gzip input. Path-only recipe relocalization, not native/mesh/material/timecap changes or full native-to-EP builder replay. No solver/current-run writes.','declaredParentGzipSha256':H(parent),'parentInput':str(a.parent_gzip),'stagedInput':str(base/'deck.xml.gz'),'committedModuleSha256':moduleHashes,'pathOnlyRecipeRelocations':relocations,'freshIsolatedResult':fresh,'reviewerSha256':H(pathlib.Path(__file__).read_bytes())};a.proof.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(fresh,indent=2))
