"""Fail-closed completed-capture/model/drive binding before interpretation; no solver."""
import argparse,pathlib,json,hashlib,io,xml.etree.ElementTree as E
from manufacturing_deck import load_deck as model_load
from runtime_deck import load_deck as run_load
p=argparse.ArgumentParser();p.add_argument('run',type=pathlib.Path);p.add_argument('model',type=pathlib.Path);p.add_argument('--drive',required=True);a=p.parse_args();sha=lambda b:hashlib.sha256(b).hexdigest();read=lambda p:json.loads(p.read_bytes())
m=read(a.model/'receipt.json');r=read(a.run/'run.json');i=read(a.run/'input.json');recipe=read(a.run/'runtime.recipe.json');proof=read(a.model/'pec-topology.json')
assert r['exitCode']==0 and r['guardStop'] is None and r['steps']==i['steps']==recipe['steps']==95934
assert 'Time for 95934 iterations' in (a.run/'solver.log').read_text()
assert pathlib.Path(recipe['modelDirectory']).resolve()==a.model.resolve(),'wrong model directory'
assert r['nativeSha256']==i['nativeSha256']==m['nativeSha256']=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6'
assert r['modelDeckSha256']==i['modelDeckSha256']==recipe['modelDeckSha256']==m['deckSha256']==proof['deckSha256']
assert proof['topologyPassed'] and i['modelTopologyProofSha256']==sha((a.model/'pec-topology.json').read_bytes())
assert m['excitedPort']==a.drive and len(m['sourceAndReceiverPorts'])==8,'drive/port metadata mismatch'
assert len({v['name'] for v in m['sourceAndReceiverPorts']})==8
assert set(r['filesSha256'])>=set(v['name']+'_'+leg+'_'+typ for v in m['sourceAndReceiverPorts'] for leg in ['P','N'] for typ in ['ut','it'])|{'input.json','runtime.recipe.json','solver.log'}
for name,h in r['filesSha256'].items():assert sha((a.run/name).read_bytes())==h,'run file changed: '+name
raw=model_load(a.model);assert sha(raw)==m['deckSha256'];actual=run_load(a.run);assert sha(actual)==r['runDeckSha256']==i['runDeckSha256']==recipe['deckSha256']
old=b'NumberOfTimesteps="1"';new=b'NumberOfTimesteps="95934"';assert raw.count(old)==1 and actual==raw.replace(old,new,1),'other physics changed'
properties={};fd=None
for event,e in E.iterparse(io.BytesIO(actual),events=['end']):
 if e.tag=='FDTD':fd=dict(e.attrib);e.clear()
 elif e.tag in ['Metal','Material','LumpedElement','ProbeBox','Excitation'] and e.get('Name') is not None:
  name=e.get('Name')
  if name.startswith('source_excite_') or name in [a.drive+'_'+leg+'_R' for leg in ['P','N']]:properties[name]=E.tostring(e)
  e.clear()
assert fd['NumberOfTimesteps']=='95934' and float(fd['endCriteria'])==1e-100
assert set(n for n in properties if n.startswith('source_excite_'))=={'source_excite_P','source_excite_N'}
port=next(v for v in m['sourceAndReceiverPorts'] if v['name']==a.drive);axis=port['axis'];sign=1 if port['NxyMm'][axis]>port['PxyMm'][axis] else -1
for leg in ['P','N']:
 ex=E.fromstring(properties['source_excite_'+leg]);res=E.fromstring(properties[a.drive+'_'+leg+'_R']);assert float(res.get('R'))==50
 assert E.tostring(ex.find('Primitives'))==E.tostring(res.find('Primitives')),'excitation is not on selected drive resistor'
 vec=[float(v) for v in ex.get('Excite').split(',')];expected=[0.,0.,0.];expected[axis]=sign;assert vec==expected
out={'completedBindingPassed':True,'nativeSha256':m['nativeSha256'],'modelDeckSha256':sha(raw),'runDeckSha256':sha(actual),'drive':a.drive,'runReceiptSha256':sha((a.run/'run.json').read_bytes()),'modelReceiptSha256':sha((a.model/'receipt.json').read_bytes()),'modelTopologyProofSha256':i['modelTopologyProofSha256'],'all32RawProbeHashesVerified':True,'actualSourceExcitationMatchesSelectedDriveRBoxes':True,'onlyRunDeckChangeIs95934TimeCap':True,'boardQualified':False};(a.run/'completed-binding.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
