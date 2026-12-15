import tarfile,pathlib,hashlib,json
p=pathlib.Path('/workspace/hdmi-release-build/output/build/linux-6.12.117');rows=[]
with tarfile.open('/workspace/hdmi-release-build/buildroot-2025.02.20/dl/linux/linux-6.12.117.tar.xz')as t:
 for m in t:
  r=pathlib.Path(*pathlib.PurePosixPath(m.name).parts[1:]);s=str(r)
  eligible=s.startswith(('scripts/','include/asm-generic/','arch/arm/include/')) or (r.name.startswith(('Makefile','Kbuild','Kconfig')) and not s.startswith('Documentation/'))
  if m.isfile()and eligible and not(p/r).exists():
   b=t.extractfile(m).read();(p/r).parent.mkdir(parents=True,exist_ok=True);(p/r).write_bytes(b);(p/r).chmod(m.mode);rows.append({'path':s,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
pathlib.Path('/workspace/hdmi-ms-original-evidence/restored-build-support.json').write_text(json.dumps(rows,indent=2)+'\n');print('restored',len(rows),sum(x['bytes']for x in rows),flush=True)
