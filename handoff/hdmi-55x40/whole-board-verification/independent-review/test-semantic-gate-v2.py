from pathlib import Path
import json,gzip,hashlib,importlib.util,collections
P=Path(__file__).parent;S=Path('/workspace/hdmi-wholeboard-si');spec=importlib.util.spec_from_file_location('semantic_gate_v2',P/'semantic-gate-v2.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);analyze=m.analyze
# Rerun exactlymeaningfulcontrols without changing anyoldcase.
def load(id):
 d=S/'cases'/id;return(d/'netlist.txt').read_text().splitlines(),json.load(open(d/'case.json')),json.load(open(d/'result.json'))
sd,p,r=load('SD_CLK-to-card-typ');good=analyze(sd,p,r,True);assert good['acceptedNecessarySemantics']
z,zp,zr=load('SYSBOOT1-video-typ');badzero=analyze(z,zp,zr);assert not badzero['acceptedNecessarySemantics']
broken=sd[:];i=next(i for i,l in enumerate(sd)if l.startswith('Rn0_'));f=broken[i].split();f[2]='intentional_isolated_route';broken[i]=' '.join(f);bad=analyze(broken,p,r);assert not bad['acceptedNecessarySemantics']and not bad['sourceProbePaths']['0'];assert [l for l in broken if l.startswith('C')]==[l for l in sd if l.startswith('C')]
u,up,ur=load('USB-HS-to-connector-typ');wrong=[l.replace('p -0.8)','p 0.8)')if l.startswith('Vsrc1 ')else l for l in u];same=analyze(wrong,up,ur);assert not same['acceptedNecessarySemantics']
spur=analyze(sd+['Cintentional_lost_load disconnected_spur 0 10p'],p,r);assert not spur['acceptedNecessarySemantics']
# Legitimate seriesRC damping: retainedLCD_DE sixpreviousDC-isolatednodes are ACconnected.
l,lp,lr=load('LCD_DE-typ');lcd=analyze(l,lp,lr);assert lcd['acceptedNecessarySemantics']and lcd['unreachableWithoutCapacitorsCount']==6 and lcd['unreachableNodeCount']==0
rows=[]
for q in json.load(open(S/'finalcase-index.json'))['cases']:
 ls,j,x=load(q['id']);a=analyze(ls,j,x);rows.append({'id':q['id'],'acceptedNecessarySemantics':a['acceptedNecessarySemantics'],'reasons':a['reasons'],'unreachableBranchNodes':a['unreachableNodeCount']})
assert sum(q['acceptedNecessarySemantics']for q in rows)==444

out={'scope':'CorrectedACbranchsemanticcontrols andold528reevaluation. Source/probeconductorpathremainsseparate; actualseriesC allowedforloadbranchreachability;GNDneverbridges. No newchannel solve.','allControlsPassed':True,'positiveSD':good,'zeroRgbRejected':badzero,'brokenSourceGroundCapsUnchangedRejected':bad,'sameSignDifferentialRejected':same,'lostGroundCapSpurRejected':spur,'positiveActualLcdSeriesRcBranch':lcd,'oldCaseNecessaryPassCount':444,'oldCaseConfirmedSourceProbeZeroFailures':66,'priorAdditional21Flags':{'legitimateLcdDeSeriesRcCases':3,'remainingUnreachableBranchCases':18,'remainingGroups':['SYSBOOT5','SYSBOOT10','GPIO2','GPIO3']},'prior441CountOverconservativeBy3LegitimateRcCases':True,'oldCases':rows,'correctedGateSha256':hashlib.sha256((P/'semantic-gate-v2.py').read_bytes()).hexdigest(),'physicalPass':False};(P/'semantic-v2-controls-and-correction.json').write_text(json.dumps(out,indent=2)+'\n');print(hashlib.sha256((P/'semantic-v2-controls-and-correction.json').read_bytes()).hexdigest(),444)
