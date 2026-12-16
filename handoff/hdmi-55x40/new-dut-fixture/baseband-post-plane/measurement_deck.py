"""Measurement-probe additions plus separately declared source waveform; no geometry change."""
import pathlib,json,hashlib
from manufacturing_deck import load_deck as base_load
sha=lambda b:hashlib.sha256(b).hexdigest()
def load_deck(directory):
 p=pathlib.Path(directory);r=json.loads((p/'measurement.recipe.json').read_bytes());raw=base_load(r['baseModelDirectory']);assert sha(raw)==r['baseDeckSha256'];base=raw;old=r['oldSourceXml'].encode();new=r['newSourceXml'].encode();assert raw.count(old)==1;raw=raw.replace(old,new,1);addition=r['addedPropertiesXml'].encode();assert raw.count(b'</Properties>')==1;raw=raw.replace(b'</Properties>',addition+b'</Properties>',1);assert raw.replace(addition+b'</Properties>',b'</Properties>',1).replace(new,old,1)==base;assert sha(raw)==r['deckSha256'];return raw
