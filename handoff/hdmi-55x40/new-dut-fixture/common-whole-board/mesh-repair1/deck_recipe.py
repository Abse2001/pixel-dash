"""Hash-checked in-memory mesh recipe; all non-grid XML bytes must stay unchanged."""
import pathlib,gzip,json,hashlib
sha=lambda b:hashlib.sha256(b).hexdigest()
def load_deck(directory):
 p=pathlib.Path(directory)
 if (p/'deck.recipe.json').exists():
  r=json.loads((p/'deck.recipe.json').read_bytes());compressed=pathlib.Path(r['baseCompressedDeckPath']).read_bytes();assert sha(compressed)==r['baseCompressedDeckSha256'];raw=gzip.decompress(compressed);assert sha(raw)==r['baseDeckSha256'];base=raw
  for v in r['replacements']:
   old=v['beforeXml'].encode();new=v['afterXml'].encode();assert raw.count(old)==1;raw=raw.replace(old,new,1)
  assert sha(raw)==r['deckSha256'];undo=raw
  for v in reversed(r['replacements']):
   new=v['afterXml'].encode();old=v['beforeXml'].encode();assert undo.count(new)==1;undo=undo.replace(new,old,1)
  assert undo==base,'physical XML changed beyond exact mesh recipe'
  return raw
 return gzip.decompress((p/'deck.xml.gz').read_bytes())
