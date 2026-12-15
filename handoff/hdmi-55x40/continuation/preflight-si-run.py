#!/usr/bin/env python3
"""Fail-closed preflight for a bounded HDMI solve; does not launch or resume a solver.
Archive mode verifies the historical pilot contract without requiring native tools.
"""
import argparse,gzip,hashlib,io,json,pathlib,shutil,subprocess,tarfile
import xml.etree.ElementTree as ET
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--deck',type=pathlib.Path)
p.add_argument('--expected-deck-sha256')
p.add_argument('--solver',type=pathlib.Path)
p.add_argument('--output',type=pathlib.Path)
p.add_argument('--cap',type=int,default=14256)
p.add_argument('--reserve-bytes',type=int,default=2**30)
p.add_argument('--archive-pilot',action='store_true')
a=p.parse_args()
def require(ok,why):
 if not ok:raise SystemExit('BLOCKED: '+why)
if a.archive_pilot:
 require(not any((a.deck,a.solver,a.output,a.expected_deck_sha256)),'archive mode takes no run paths')
 root=pathlib.Path(__file__).resolve().parents[1]/'recovered-tmds'
 with tarfile.open(root/'tx2-separate-pilot-evidence.tar.gz') as t:
  plan=json.load(t.extractfile('tx2-separate-pilot-plan.json'))
  receipt=json.load(t.extractfile('tx2-separate-pilot-run/receipt.json'))
  raw=t.extractfile('tx2-separate-pilot-run/raw-captures.tar.gz').read()
 require(plan['steps']==a.cap and plan['deckSha256']==receipt['deckSha256'],'pilot cap/deck receipt mismatch')
 require(hashlib.sha256(raw).hexdigest()==receipt['archiveSha256'],'pilot raw archive mismatch')
 require(receipt['capReached'],'pilot cap not recorded')
 print(json.dumps(dict(archiveContractVerified=True,steps=plan['steps'],deckSha256=plan['deckSha256'],native=plan['native'],solverReplayReady=False,missing=['exact deck bytes','native solver','native operator/checkpoint dependencies']),indent=2))
else:
 require(all((a.deck,a.expected_deck_sha256,a.solver,a.output)),'supply exact deck, expected hash, solver and new output directory')
 require(0<a.cap<=60040,'cap must be 1..60040')
 require(a.reserve_bytes>=2**30,'reserve must be at least 1 GiB')
 require(a.deck.is_file() and a.solver.is_file(),'deck or solver missing')
 raw=a.deck.read_bytes()
 if a.deck.suffix=='.gz':raw=gzip.decompress(raw)
 require(hashlib.sha256(raw).hexdigest()==a.expected_deck_sha256,'deck SHA mismatch')
 fd=ET.fromstring(raw).find('FDTD')
 require(fd is not None and int(fd.get('NumberOfTimesteps'))==a.cap,'native deck cap differs from requested cap')
 require(0<float(fd.get('endCriteria'))<=1e-5,'native residual criterion above −50 dB')
 require(not a.output.exists(),'output must be new; never overwrite saved captures')
 require(a.output.parent.is_dir(),'output parent missing')
 require(shutil.disk_usage(a.output.parent).free>=a.reserve_bytes,'insufficient free disk reserve')
 busy=[]
 for f in pathlib.Path('/proc').glob('[0-9]*/comm'):
  try:
   if f.read_text().strip().lower()=='openems':busy.append(f.parent.name)
  except (OSError,ProcessLookupError):pass
 require(not busy,'another native solver is running: '+','.join(busy))
 print(json.dumps(dict(preflightPassed=True,launchAuthorized=False,fieldStateResumed=False,command=[str(a.solver.resolve()),str((a.output/'verified-deck.xml').resolve()),'--engine=multithreaded','--numThreads=1'],workingDirectory=str(a.output.resolve()),reserveBytes=a.reserve_bytes,contract='Coordinator acquires sole slot, stages uncompressed verified XML, creates new output, starts process and monitors free disk. Stop gracefully below reserve; preserve log/terminal hashes and exit cause. Recheck geometry binding and operator readback before qualification. No native restart checkpoint is implied.'),indent=2))
