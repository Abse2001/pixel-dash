"""Stage fresh working copies; frozen evidence remains unchanged. No solves/network."""
import pathlib,sys,json,hashlib,shutil
root=pathlib.Path(__file__).resolve().parent;out=pathlib.Path(sys.argv[1]).resolve();assert not out.exists();out.mkdir(parents=True);adapt=[]
for folder in ['adapted','reference','inputs4f','assets']:
 shutil.copytree(root/folder,out/folder)
for f in (root/'frozen-source').glob('*.py'):
 raw=f.read_bytes();new=raw.replace(b'/workspace/hdmi-ms-new-sims',str(out).encode()).replace(b'/workspace/hdmi-baseline/source/pipeline/module/native_pad_geometry.py',str(out/'assets/native_pad_geometry.py').encode());(out/f.name).write_bytes(new);adapt.append({'name':f.name,'frozenSha256':hashlib.sha256(raw).hexdigest(),'stagedSha256':hashlib.sha256(new).hexdigest(),'change':'Only historical workspace/helper path substitution. Algorithms unchanged.'})
# Direct helper dependency path in source is now local, with the exact published helper bytes.
assert hashlib.sha256((out/'assets/native_pad_geometry.py').read_bytes()).hexdigest()=='ab0420bd220a04041d5684c25c743d108a51a6606f5f919f66fe449e71c5257c'
for name,h in json.loads((out/'inputs4f/manifest.json').read_text())['filesSha256'].items():assert hashlib.sha256((out/'inputs4f'/name).read_bytes()).hexdigest()==h
(out/'portable-adaptation.json').write_text(json.dumps(adapt,indent=2)+'\n');print(out)
