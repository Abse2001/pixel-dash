#!/usr/bin/env python3
"""Restore only missing byte-pinned source duplicates. Never overwrite live source edits."""
import pathlib,json,gzip,hashlib,tarfile,shutil,os,argparse
p=pathlib.Path(__file__).parent;ap=argparse.ArgumentParser();ap.add_argument('--check-only',action='store_true');args=ap.parse_args();r=json.loads((p/'prune-receipt.json').read_text());archive=pathlib.Path(r['archive']);root=pathlib.Path(r['liveKernel']);sha=lambda q:hashlib.file_digest(q.open('rb'),'sha256').hexdigest();assert sha(archive)==r['archiveSha256'];assert sha(p/'pruned-archive-identical-ch.jsonl.gz')==r['inventorySha256']
with gzip.open(p/'pruned-archive-identical-ch.jsonl.gz','rt') as f:wanted={x['path']:x for x in map(json.loads,f)}
missing={k:v for k,v in wanted.items() if not (root/k).exists()};needed=sum(q['bytes'] for q in missing.values())
if args.check_only:
 print(json.dumps({'missingFiles':len(missing),'requiredLogicalBytes':needed,'freeBytes':shutil.disk_usage(root).free,'twoGiBGuardWouldPass':shutil.disk_usage(root).free-needed>=2*1024**3,'filesWritten':False}));raise SystemExit(0)
assert shutil.disk_usage(root).free-needed>=2*1024**3,'Restorewouldbreach2GiBfreeguard;reclaimownedtransientsfirst'
restored=0
with tarfile.open(archive,'r|xz') as tf:
 for m in tf:
  bits=pathlib.PurePosixPath(m.name).parts
  if not m.isfile() or len(bits)<2:continue
  assert '..'not in bits;rel='/'.join(bits[1:])
  if rel not in missing:continue
  target=root/rel
  if target.exists():continue
  target.parent.mkdir(parents=True,exist_ok=True);tmp=target.with_name(target.name+'.restore-tmp')
  if tmp.exists():
   assert tmp.is_file() and not tmp.is_symlink();tmp.unlink()
  with tf.extractfile(m) as src,tmp.open('xb') as dst:shutil.copyfileobj(src,dst)
  assert sha(tmp)==missing[rel]['sha256'];os.replace(tmp,target);restored+=1
assert restored==len(missing)
marker=root/'SOURCE_PRUNED.RESTORE_FIRST'
if marker.exists():marker.unlink()
print(json.dumps({'restoredMissingOnly':restored,'overwroteExistingFiles':False,'hardwareBooted':False}))
