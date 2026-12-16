"""Explicit conditional VIP/PTH manufacturing interpretation; never edits native CAD."""
import pathlib,json,hashlib,re,collections
from xml.etree import ElementTree as E
from deck_recipe import load_deck as mesh_load
sha=lambda b:hashlib.sha256(b).hexdigest()
def apply_process(base,c):
 raw=base;changes=[]
 for tag,name,primitive,old,new,count in [('Material','via_air_bores','Cylinder',5,20,1027),('Metal','via_barrels_engineering_wall','LinPoly',10,30,2054)]:
  pattern=('<'+tag+r'\b(?=[^>]*\bName="'+re.escape(name)+r'")[^>]*>.*?</'+tag+'>').encode();match=re.search(pattern,raw,re.S);assert match is not None
  before=match[0];needle=('<'+primitive+' Priority="'+str(old)+'"').encode();replacement=('<'+primitive+' Priority="'+str(new)+'"').encode();assert before.count(needle)==count;after=before.replace(needle,replacement);raw=raw[:match.start()]+after+raw[match.end():];changes.append((before,after))
 groups=collections.defaultdict(list)
 for v in c['vipVias']:groups[v['net']].append(v)
 caps=[];nextid=c['nextPropertyId']
 for net in sorted(groups):
  prop=E.Element('Metal',ID=str(nextid),Name='nominal_vip_outer_caps_'+net);nextid+=1;pr=E.SubElement(prop,'Primitives')
  for v in groups[net]:
   for ly,z,t in [('top',.4812,.035),('bottom',-.5162,.035)]:
    q=E.SubElement(pr,'LinPoly',Priority='40',Elevation=format(z,'.17g'),Length=format(t,'.17g'),NormDir='2')
    for x,y in v['landOuterContour']:E.SubElement(q,'Vertex',X1=format(x,'.17g'),X2=format(y,'.17g'))
  caps.append(E.tostring(prop))
 appended=b''.join(caps);assert raw.count(b'</Properties>')==1;raw=raw.replace(b'</Properties>',appended+b'</Properties>',1)
 undo=raw.replace(appended+b'</Properties>',b'</Properties>',1)
 for before,after in reversed(changes):assert undo.count(after)==1;undo=undo.replace(after,before,1)
 assert undo==base,'undeclared nativeCu/fixture/material/mesh changed'
 return raw,{'allParentBytesRestoredAfterOnlyDeclaredPriorityAndCapUndo':True,'capCount':2*len(c['vipVias']),'capPropertyCount':len(groups),'airPriority':20,'barrelPriority':30,'capPriority':40,'allRawNativeCuAndFixturesUnchanged':True}
def load_deck(directory):
 p=pathlib.Path(directory)
 if not(p/'manufacturing.recipe.json').exists():return mesh_load(p)
 r=json.loads((p/'manufacturing.recipe.json').read_bytes());base=mesh_load(pathlib.Path(r['baseMeshModelDirectory']));assert sha(base)==r['baseMeshDeckSha256'];cb=pathlib.Path(r['processContractPath']).read_bytes();assert sha(cb)==r['processContractSha256'];raw,proof=apply_process(base,json.loads(cb));assert sha(raw)==r['deckSha256'];return raw
