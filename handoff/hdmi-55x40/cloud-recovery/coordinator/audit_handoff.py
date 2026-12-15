"""Read pinned HDMI handoffs fully and inventory portable evidence references."""
import argparse, hashlib, json, re, subprocess
from pathlib import Path
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('repository', type=Path)
parser.add_argument('output', type=Path)
args=parser.parse_args()
ROOT=args.repository.resolve()
OUT=args.output.resolve()
OUT.mkdir(parents=True, exist_ok=True)
paths=['HANDOFF-HDMI-55x40.md','handoff/hdmi-55x40/README.md']
report={'revision':subprocess.check_output(['git','-C',str(ROOT),'rev-parse','HEAD'],text=True).strip(),'scope':'File integrity and reference availability only; no electrical or manufacturing qualification.','documents':[],'archives':[]}
for p in paths:
    raw=(ROOT/p).read_bytes(); body=raw.decode()
    links=re.findall(r'\]\(([^)]+)\)',body)
    local=sorted(set(x for x in links if x.startswith('/workspace/')))
    relative=sorted(set(x for x in links if not x.startswith(('http:','https:','/','#'))))
    report['documents'].append({'path':p,'sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),'lines':len(body.splitlines()),'oldWorkspaceReferences':len(local),'oldWorkspaceAvailable':sum(Path(x).exists() for x in local),'relativeReferences':[{'target':x,'existsAtPinnedCheckout':(ROOT/p).parent.joinpath(x).exists()} for x in relative]})
for p in sorted((ROOT/'handoff/hdmi-55x40').rglob('*.gz')):
    raw=p.read_bytes(); report['archives'].append({'path':str(p.relative_to(ROOT)),'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
(OUT/'handoff-integrity.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps({'revision':report['revision'],'documents':[{'path':x['path'],'bytes':x['bytes'],'oldWorkspaceReferences':x['oldWorkspaceReferences'],'oldWorkspaceAvailable':x['oldWorkspaceAvailable'],'missingRelative':[y['target'] for y in x['relativeReferences'] if not y['existsAtPinnedCheckout']]} for x in report['documents']],'archivesHashed':len(report['archives'])},indent=2))
