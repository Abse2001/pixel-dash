import resource,pathlib,json,time,hashlib
resource.setrlimit(resource.RLIMIT_AS,(8*2**30,8*2**30))
s=pathlib.Path('/workspace/hdmi-ms-fast-screen/cross-section.py').read_text().split('rows=[]\nfor lane in')[0]
s=s.replace('def solve(case,h,span=2.):','def solve(case,h,span=2.,zhalf=.85):').replace('round(1.7/h)','round(2*zhalf/h)').replace('np.linspace(-.85+h/2,.85-h/2,nz)','np.linspace(-zhalf+h/2,zhalf-h/2,nz)')
exec(s)
c=json.loads(pathlib.Path('/workspace/hdmi-ms-fast-screen/cross-sections.json').read_text());case=next(r for r in c['rows'] if r['lane']=='TX2');t=time.monotonic();r=solve(case,.005,span=3.,zhalf=1.5)
o={'lane':'TX2','purpose':'Far-box numerical sensitivity only. Ground intervals remain exact earlier +/-2mm slice; added far space has no invented native metal.','sourcePrefixTransformSha256':hashlib.sha256(s.encode()).hexdigest(),'old5um':case['solves'][-1],'largerBox5um':r,'halfSpanMm':3,'halfHeightMm':1.5,'wallSeconds':time.monotonic()-t};pathlib.Path('/workspace/hdmi-ms-fast-screen/far-boundary.json').write_text(json.dumps(o,indent=2)+'\n');print(o)
