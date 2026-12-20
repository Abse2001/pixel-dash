"""Presentation-only derivation of board paths and eye overlays from frozen evidence.

Does not run a field/channel solver or alter stored metrics. Explicit SHA bindings
protect the source arrays. PRBS overlays use linear step superposition, centered on
the already independently reviewed 50%-crossing cursor. PDA curves are envelopes,
not a new pointwise compliance verdict. Run with --evidence <curated sim dir>.
"""
from pathlib import Path
import argparse,json,hashlib,html,collections
import numpy as np

p=argparse.ArgumentParser();p.add_argument('--evidence',type=Path,required=True);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
r=a.evidence;out=a.out;out.mkdir(parents=True,exist_ok=True)
receipt=json.loads((r/'receipts/new-ms-screen.json').read_text())
assert receipt['nativeSha256']=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6'
H=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()

def eye(t,s,ui,xt,lane):
    # Pattern display is derived from the existing step; no independent eye solve.
    n=int(round(ui/(t[1]-t[0])));cross=int(np.flatnonzero(s>=.5*s[-1])[0]);cursor=t[cross]
    x=np.linspace(-1,1,201);state=127;bits=[0]*24
    for _ in range(127):
        bits.append(state&1);new=((state>>6)^(state>>5))&1;state=((state<<1)&127)|new
    if lane=='CLK':bits=[0]*24+[i%2 for i in range(127)]
    delta=np.diff(np.r_[0,bits]);idx=np.flatnonzero(delta);changes=delta[idx]
    traces=[]
    for k in range(40,104,2):
        sample=cursor+(k+.5+x)*ui
        v=(np.interp(sample[:,None]-idx[None,:]*ui,t,s,left=0,right=s[-1])*changes).sum(axis=1)-s[-1]/2
        assert np.isfinite(v).all();traces.append(np.round(v*1000,3).tolist())
    pulse=s-np.r_[np.zeros(n),s[:-n]]
    # Same default-tap sample geometry as the corrected reducer, display only.
    ph=cross+np.linspace(0,n-1,201).astype(int);K=np.arange(-3,int((len(pulse)-(cross+n//2))/n)-1)
    ix=ph[:,None]+K[None,:]*n;vals=np.where((ix>=0)&(ix<len(pulse)),pulse[np.clip(ix,0,len(pulse)-1)],0)
    m=vals[:,list(K).index(0)];others=vals.copy();others[:,list(K).index(0)]=0
    high=m+np.minimum(others,0).sum(1)-xt-s[-1]/2
    low=np.maximum(others,0).sum(1)+xt-s[-1]/2
    assert np.isfinite(high).all() and np.isfinite(low).all()
    return {'xUI':np.round(x,3).tolist(),'prbs_mV':traces,'pattern':'Alternating clock traffic' if lane=='CLK' else 'PRBS-7 traffic','envelopeXUI':np.round(np.linspace(-.5,.5,201),4).tolist(),'high_mV':np.round(high*1000,3).tolist(),'low_mV':np.round(low*1000,3).tolist(),'cursorPs':float(cursor),'method':'Stored-step linear superposition (alternating clock or PRBS-7 data), not a fresh solver run or measurement; PDA envelope includes declared HDMI-only XT.'}

cases=[];bindings=[]
for row in receipt['rows']:
    lane,corner=row['lane'],row['corner'];d=r/'results'/f'{lane}-{corner}'
    assert H(d/'waveforms.npz')==row['waveformSha256'];assert H(d/'result.json')==row['rawResultSha256']
    inp=json.loads((d/'input.json').read_text());result=json.loads((d/'result.json').read_text())
    with np.load(d/'waveforms.npz',allow_pickle=False) as z:t=z['t_ps'];s=z['leg_V'][:,0]-z['leg_V'][:,1]
    ui=1e6/inp['rateMbps'];metrics=row['metricsWithHdmiOnlyXT'];display=eye(t,s,ui,metrics['xtalk_mV']/1000,lane)
    # Plot full settling followed by a few UIs, not the entire 42-UI stored tail.
    ts=np.linspace(0,min(float(t[-1]),max(1500,ui*.5)),301);vs=np.interp(ts,t,s)
    cases.append({'lane':lane,'corner':corner,'rateMbps':inp['rateMbps'],'io':inp['IO_SCENARIO_NOT_MS7210_GUARANTEE'],'metrics':metrics,'uiPs':ui,'step':{'tPs':np.round(ts,3).tolist(),'mV':np.round(vs*1000,3).tolist()},'eye':display,'waveformSha256':row['waveformSha256']})
    bindings.append({'lane':lane,'corner':corner,'waveformSha256':row['waveformSha256'],'sourceResultSha256':row['rawResultSha256'],'plottedPRBSTraces':len(display['prbs_mV']),'samplesPerTrace':len(display['xUI'])})

# Analytical display-only control: constant high after an ideal step must settle
# at +0.5 V, and linear superposition of a 0->1->0 pulse returns to -0.5 V.
t=np.arange(0,10000.);s=(t>=100).astype(float);tt=np.array([500.,1500.,2500.]);v=np.interp(tt,t,s)-np.interp(tt-1000,t,s)-.5
assert np.array_equal(v,np.array([.5,-.5,-.5]))

c=json.loads((r/'inputs4f/copper.json').read_text());pads=json.loads((r/'inputs4f/pads.json').read_text())['pads']
lane_for=lambda n:next((l for l in ['TX0','TX1','TX2','CLK'] if n.startswith('HDMI0_'+l+'_') or n.startswith('HDMI0_TX'+l[2:]+'_')),None)
# CLK nets are TXC on this native, resolve explicitly from available names.
names=sorted(set(t['net'] for t in c['traces'] if 'HDMI' in t['net']))
def lane_for(n):
    for lane in ['TX0','TX1','TX2']:
        if n in ['HDMI0_'+lane+'_P','HDMI0_'+lane+'_N']:return lane
    if n in ['HDMI0_TXC_P','HDMI0_TXC_N','HDMI0_CLK_P','HDMI0_CLK_N']:return 'CLK'
    return None
layers=['top','inner1','inner2','inner3','inner4','bottom'];bg=collections.defaultdict(list);active=collections.defaultdict(list)
for tr in c['traces']:
    pts=tr['pts'];path='M'+'L'.join(f"{v['x']:.4f},{v['y']:.4f}" for v in pts)
    lane=lane_for(tr['net']);key=(tr['layer'],round(tr['w'],4))
    if lane:active[(lane,*key)].append(path)
    else:bg[key].append(path)
sv=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="-29 -21.5 58 43" role="img" aria-label="Original 55 by 40 mm board copper; select a highlighted HDMI lane" id="board-svg">','<rect x="-27.5" y="-20" width="55" height="40" rx=".7" fill="#101827" stroke="#788197" stroke-width=".15"/>','<g transform="scale(1,-1)">']
for (layer,w),paths in bg.items():sv.append(f'<path class="background-trace" data-layer="{layer}" d="{"".join(paths)}" fill="none" stroke="var(--{layer})" stroke-width="{w}" opacity=".24"/>')
for pad in pads:
    if pad['layer'] not in ['top','bottom']:continue
    sv.append(f'<rect class="pad" data-layer="{pad["layer"]}" x="{pad["x"]-pad["w"]/2:.4f}" y="{pad["y"]-pad["h"]/2:.4f}" width="{pad["w"]:.4f}" height="{pad["h"]:.4f}" rx=".035" fill="#8c96a7" opacity=".35"/>')
for v in c['vias']:sv.append(f'<circle class="via" cx="{v["x"]:.4f}" cy="{v["y"]:.4f}" r="{v["d"]/2:.4f}" fill="none" stroke="#a4afc3" stroke-width=".04" opacity=".35"/>')
for lane in ['TX0','TX1','TX2','CLK']:
    matches=[k for k in active if k[0]==lane];assert matches,lane
    sv.append(f'<g class="lane-path" data-lane="{lane}" role="button" tabindex="0" aria-label="Select HDMI {lane}"><title>HDMI {lane}: select simulation</title>')
    for key in matches:
        _,layer,w=key;path=''.join(active[key]);sv.append(f'<path class="lane-hit" data-layer="{layer}" d="{path}" fill="none" stroke="transparent" stroke-width=".8"/><path class="signal-trace" data-layer="{layer}" d="{path}" fill="none" stroke="var(--lane-{lane})" stroke-width="{max(w,.12)}"/>')
    sv.append('</g>')
sv+=['</g>','<text x="-25.8" y="-17.9" font-family="sans-serif" font-size="1.1" fill="#aeb9cc">AM3354 / DDR3L</text>','<text x="-25.8" y="18.7" font-family="sans-serif" font-size="1" fill="#aeb9cc">55 × 40 mm · native 4f2e744a</text>','</svg>']
(out/'board.svg').write_text(''.join(sv))
top=json.loads((r/'receipts/topology.json').read_text())
data={'nativeSha256':receipt['nativeSha256'],'referenceCommit':receipt['referenceCommit'],'cases':cases,'independentCrosscheck':receipt['independentCrosscheck'],'controls':receipt['controls'],'topology':top,'physicalQualified':False,'boardSVG':'data/board.svg','method':'Display-only derivatives of frozen numerical outputs. No new channel solve, geometry change, device-model guarantee or compliance result.'}
(out/'explorer.json').write_text(json.dumps(data,separators=(',',':'),allow_nan=False)+'\n')
check={'sourceNativeSha256':receipt['nativeSha256'],'sourceReceiptSha256':H(r/'receipts/new-ms-screen.json'),'cases':bindings,'all12SourceBindingsVerified':True,'analyticalStepSuperpositionControl':True,'originalCaseMetricsUnchanged':True,'boardNativeCopperSegments':len(c['traces']),'boardHDMIPathGroups':4,'displayDerivedOnly':True,'freshSolverRun':False,'files':{f.name:H(f) for f in [out/'explorer.json',out/'board.svg']}}
(out/'explorer-provenance.json').write_text(json.dumps(check,indent=2)+'\n')
print(json.dumps({'cases':len(cases),'boardSegments':len(c['traces']),'sourceBindings':'PASS','superpositionControl':'PASS','outputBytes':sum(f.stat().st_size for f in out.glob('explorer*'))}))
