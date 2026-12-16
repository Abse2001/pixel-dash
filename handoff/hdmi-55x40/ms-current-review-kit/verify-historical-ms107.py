#!/usr/bin/env python3
"""Verify unchanged42-input MS107 manifest with explicit17-source archive resolution."""
from pathlib import Path
import hashlib,json
P=Path(__file__).resolve().parent;R=P.parents[2];H=lambda b:hashlib.sha256(b).hexdigest();archive=P/'historical-ms107';mapping=json.loads((archive/'source-snapshot.json').read_text());manifest=(P/'SHA256SUMS').read_bytes();assert H(manifest)=='2d299f7889fc6fe6c304dad088b28f9368b2cf55d0bea048fb7395f1b96117d0'==mapping['unchanged42ManifestSha256'];sources={q['path']:q['sha256'] for q in mapping['sources']};assert len(sources)==17;assert set(sources)=={line.split(None,1)[1] for line in manifest.decode().splitlines() if line.split(None,1)[1].startswith('software/am3354-cm4/')};rows=[]
for line in manifest.decode().splitlines():
 digest,name=line.split(None,1);f=Path(name);assert not f.is_absolute() and '..' not in f.parts;resolved=archive/f if name in sources else R/f
 if name in sources:assert digest==sources[name]
 assert H(resolved.read_bytes())==digest,name;rows.append({'path':name,'resolvedTo':'explicitMS107sourceSnapshot' if name in sources else 'retainedOriginalRepositoryArtifact','sha256':digest})
assert len(rows)==42;print(json.dumps({'passed':True,'lineage':'MS107_HISTORICAL_KNOWN_WRONG_INIT_WIRE_ORDER','manifestBytesUnchanged':True,'inputFilesVerified':42,'archivedCanonicalSources':17,'retainedOtherArtifacts':25,'files':rows,'manufacturingApproval':False},indent=2))
