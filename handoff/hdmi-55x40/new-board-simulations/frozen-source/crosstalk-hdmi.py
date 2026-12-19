import resource,json,time
resource.setrlimit(resource.RLIMIT_AS,(3*2**30,3*2**30))
from configure import *
cu=json.loads((BASE/'inputs4f/copper.json').read_text());cu['traces']=[t for t in cu['traces'] if t['net'].startswith(('HDMI0_TX','HDMI0_CLK'))];xt=engine.Xtalk(cu);rows=[];start=time.monotonic()
for corner,amp,tr in [('typ',.5,75),('weak_heavy',.4,100),('strong_light',.6,75)]:
 engine.agg_class=lambda net:(amp,tr) if net.startswith(('HDMI0_TX','HDMI0_CLK')) else None
 for lane in ['TX0','TX1','TX2','CLK']:
  nets=[f'HDMI0_{lane}_P',f'HDMI0_{lane}_N'];vals=[xt.leg_noise(n,set(nets),(10000-50)/(10000+50)) for n in nets];agg={k:abs(vals[0].get(k,0)-vals[1].get(k,0)) for k in set(vals[0])|set(vals[1])};rows.append({'lane':lane,'corner':corner,'assumedAggressorLegV':amp,'assumed20to80EdgePs':tr,'sourceReflectionScenario':(10000-50)/(10000+50),'differentialWorstAlignedTop8BoundV':sum(sorted(agg.values(),reverse=True)[:8]),'aggressorContributionsV':agg})
(BASE/'hdmi-only-crosstalk.json').write_text(json.dumps({'rows':rows,'wallSeconds':time.monotonic()-start,'scope':'Reference same-layerparallel NEXT/FEXT approximation, actualHDMIrouting only; allsame-timeworstalignment. ExcludesotherGPIO/DDR/broadside/actualreturnpath andactualchipcorrelation; nottotalboardcrosstalk or guaranteedphysicalbound.'},indent=2)+'\n');print([(r['lane'],r['corner'],r['differentialWorstAlignedTop8BoundV']) for r in rows])
