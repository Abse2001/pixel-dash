import pathlib,json,hashlib,time
from configure import *
cu=json.loads((BASE/'inputs4f/copper.json').read_text());pads=json.loads((BASE/'inputs4f/pads.json').read_text())['pads'];channel.model=lambda *a,**k:(50.,7.) # geometry-only probe, not line-value result
rows=[]
for lane in ['TX0','TX1','TX2','CLK']:
 for leg in ['P','N']:
  net=f'HDMI0_{lane}_{leg}';ch=channel.Channel(cu,pads,net,net+'_');path=ch.main_path('U_HDMI','J2');rows.append({'net':net,'padRefs':list(ch.pads),'mainPath':path,'nativeOverlapContacts':ch.native_overlap_contacts,'edges':len(ch.edges),'viaChains':len(ch.via_nodes)})
assert len(rows)==8 and all(v['viaChains']==2 for v in rows)
(BASE/'topology.json').write_text(json.dumps({'scope':'Native-polygon-adapted source→sink connectivity, dummy50ohm/7psmm ONLY for geometry graph; no electricalvalues fromthis test.','rows':rows,'all8SourceToSinkPathsFound':True,'nativeSha256':'4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6'},indent=2)+'\n');print('All8source-sink pathsfound;2viachains each')
