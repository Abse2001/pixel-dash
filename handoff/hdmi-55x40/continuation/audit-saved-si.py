#!/usr/bin/env python3
"""Audit sealed TMDS archives without extraction or solver load; emit JSON to stdout."""
import hashlib,io,json,pathlib,re,tarfile
ROOT=pathlib.Path(__file__).resolve().parents[1]/'recovered-tmds'
def sha(b): return hashlib.sha256(b).hexdigest()
def archive(path):
 with tarfile.open(path,mode='r:gz') as t:
  out={}
  for m in t:
   p=pathlib.PurePosixPath(m.name)
   if p.is_absolute() or '..' in p.parts or m.issym() or m.islnk(): raise ValueError(m.name)
   if m.isfile():out[m.name]=t.extractfile(m).read()
  return out
archives={p.name:dict(bytes=p.stat().st_size,sha256=sha(p.read_bytes())) for p in sorted(ROOT.glob('*.tar.gz'))}
native=archive(ROOT/'native-terminal-captures.tar.gz')
m=json.loads((ROOT/'manifest.json').read_text()); assert archives['native-terminal-captures.tar.gz']['sha256']==m['archiveSha256']
for n,v in m['files'].items():assert len(native[n])==v['bytes'] and sha(native[n])==v['sha256'],n
pilot=archive(ROOT/'tx2-separate-pilot-evidence.tar.gz'); receipt=json.loads(pilot['tx2-separate-pilot-run/receipt.json']); plan=json.loads(pilot['tx2-separate-pilot-plan.json'])
rawbytes=pilot['tx2-separate-pilot-run/raw-captures.tar.gz'];assert sha(rawbytes)==receipt['archiveSha256']
with tarfile.open(fileobj=io.BytesIO(rawbytes),mode='r:gz') as t:raw={m.name:t.extractfile(m).read() for m in t if m.isfile()}
for n,h in receipt['rawSha256'].items():assert sha(raw[n])==h,n
energy=re.findall(r'Timestep:\s*(\d+).*?Energy:.*?\(([-\d.]+)dB\)',raw['solver.log'].decode())
traces={}
for n in receipt['rawSha256']:
 if n=='solver.log':continue
 rows=[[float(x) for x in l.split()] for l in raw[n].decode().splitlines() if l and not l.startswith(('%','#'))]
 assert all(len(r)==2 for r in rows) and all(a[0]<b[0] for a,b in zip(rows,rows[1:]))
 peak=max(abs(r[1]) for r in rows)
 traces[n]=dict(samples=len(rows),startSeconds=rows[0][0],endSeconds=rows[-1][0],peakAbs=peak,endToPeakAbs=abs(rows[-1][1])/peak if peak else None)
controlled={}
for lane in ['tx1','tx2']:
 a=archive(ROOT/f'{lane}-controlled-raw.tar.gz'); r=json.loads(a['diagnostic-receipt.json'])
 for n,h in r.get('terminalSha256',{}).items(): assert sha(a[n])==h,n
 controlled[lane]=r
print(json.dumps(dict(scope='Sealed baseline evidence audit; no solver rerun or current-board qualification',baseline='8f68e73f381c631ee3cd705da96f59867f87c9e4',archives=archives,nativeManifestFilesVerified=len(m['files']),pilotRawFilesVerified=len(receipt['rawSha256']),pilotNative=plan['native'],pilotDeck=plan['deckSha256'],pilotPlannedHorizonNs=plan['horizonNs'],pilotCapReached=receipt['capReached'],pilotLastLoggedStep=int(energy[-1][0]),pilotLastLoggedResidualDb=float(energy[-1][1]),pilotResidualTargetDb=-50,pilotResidualPassed=float(energy[-1][1])<=-50,pilotTraces=traces,controlledReceipts=controlled),indent=2))
