"""Check archived snapshot integrity; success does NOT mean board acceptance."""
from pathlib import Path
import gzip,hashlib,json
R=Path(__file__).resolve().parent
m=json.loads((R/'manifest.json').read_text())
for name,digest in m['filesSha256'].items():
 assert hashlib.sha256((R/name).read_bytes()).hexdigest()==digest,name
for name,q in m['compressedArtifacts'].items():
 raw=gzip.decompress((R/name).read_bytes())
 assert len(raw)==q['decodedBytes'] and hashlib.sha256(raw).hexdigest()==q['decodedSha256'],name
n=json.loads(gzip.decompress((R/'evidence/exact-native-connectivity.json.gz').read_bytes()))
assert n['circuitSha256']==m['modelCircuitSha256']
assert not n['shorts'] and not n['pass_'] and len(n['disconnectedNets'])==6
print('Snapshot integrity PASS. Board acceptance FAIL: six disconnected nets.')
print(json.dumps(n['disconnectedNets'],sort_keys=True))
