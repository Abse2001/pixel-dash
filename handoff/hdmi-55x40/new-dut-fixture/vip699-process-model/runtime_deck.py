import pathlib,json,hashlib
from manufacturing_deck import load_deck as model_load
sha=lambda b:hashlib.sha256(b).hexdigest()
def load_deck(p):
 p=pathlib.Path(p);r=json.loads((p/'runtime.recipe.json').read_bytes());raw=model_load(pathlib.Path(r['modelDirectory']));assert sha(raw)==r['modelDeckSha256'];old=b'NumberOfTimesteps="1"';new=('NumberOfTimesteps="'+str(r['steps'])+'"').encode();assert raw.count(old)==1;out=raw.replace(old,new,1);assert out.replace(new,old,1)==raw and sha(out)==r['deckSha256'];return out
