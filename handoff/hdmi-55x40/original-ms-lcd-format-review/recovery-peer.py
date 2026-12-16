#!/usr/bin/env python3
from pathlib import Path
import json,hashlib,gzip,subprocess,re,tempfile
P=Path(__file__).parent;H=lambda b:hashlib.sha256(b).hexdigest();proof=json.loads((P/'retained-source-object-proof.json').read_text())
for f,v in json.loads((P/'manifest.json').read_text()).items():assert H((P/f).read_bytes())==v['sha256']
for file,h in proof['inputSha256'].items():assert H(Path(file).read_bytes())==h
for name,h in proof['fbHelperSourcesFromPinnedLinuxArchive'].items():assert H(gzip.decompress((P/(name+'.gz')).read_bytes()))==h
cpuPdf=Path('/workspace/hdmi-component-evidence/am3354.pdf');msPdf=Path('/workspace/hdmi-ms-original-evidence/ms7210-primary.pdf');assert H(cpuPdf.read_bytes())==proof['primaryCPUsha256'] and H(msPdf.read_bytes())==proof['primaryMSsha256'];cpuText=subprocess.check_output(['pdftotext','-layout',str(cpuPdf),'-']).decode();msText=subprocess.check_output(['pdftotext','-layout',str(msPdf),'-'],stderr=subprocess.DEVNULL).decode();dp=lambda t:{int(a):int(b) for a,b in re.findall(r'^D(\d+)\s+(\d+)\s',t,re.M)};assert dp(msText)==dp(Path('/workspace/hdmi-ms-ddr-config-review/ms7210-readable.txt').read_text())
roles=json.loads((P/'primary23-cpu-role-check.json').read_text())['primaryRows'];assert len(roles)==23
for q in roles:assert re.search(r'^\S+\s+'+q['cpuBall']+r'\s+'+q['primaryZCZFunction']+r'\s',cpuText,re.M),(q)
up=P/'bind-physical.py';code=up.read_text();old="p=Path('/workspace/hdmi-ms-lcd-format-review')";assert code.count(old)==1
with tempfile.TemporaryDirectory(prefix='ms-lcd-peer-') as tmp:
 exec(compile(code.replace(old,'p=Path('+repr(tmp)+')'),str(up),'exec'),{'__file__':str(up)});actual=json.loads((Path(tmp)/'physical-binding.json').read_text());assert actual==json.loads((P/'physical-binding.json').read_text())
assert [q['msPin'] for q in actual['data16']]==[dp(msText)[d] for d in list(range(3,8))+list(range(10,16))+list(range(19,24))]
bits=[int(q['msPrimaryFunction'][1:]) for q in actual['data16']]
for w in range(65536):assert sum(((w>>i)&1)<<d for i,d in enumerate(bits))==(((w>>11)&31)<<19)|(((w>>5)&63)<<10)|((w&31)<<3)
assert {r for q in actual['data16']+actual['controls7'] for r in q['seriesResistorPath']}=={'R_LCD_TERM8','R_LCD_TERM10','R_LCD_TERM12_TRIAL','R_LCD_PCLK_SRC'}
out={'passed':True,'all12RetainedSourceObjectConfigDtbHashesVerified':True,'threeArchivedHelperSourcesHashVerified':True,'freshPrimary23CpuRolesAndAllMsDataNumbersMatch':True,'freshPhysicalReportAllFieldsEqual':True,'all65536ZeroFilledRgb565WordsMatch':True,'seriesResistorCohortsExplicitNotEquated':True,'defaultFormatScope':'Retained tilcdc/fbdev source path selects16bpp/RGB565; directKMS24-bit choices remain advertised, not force-filtered. This peer doesnot observe a physical pixel, register state or opaqueMSsamplingmode.','canonicalFirmwareInputsOrNativeChanged':False,'hardwareSamplingQualified':False,'checkerSha256':H(up.read_bytes()),'reviewerSha256':H(Path(__file__).read_bytes())};(P/'recovery-peer.json').write_text(json.dumps(out,indent=2)+'\n');print('PASS LCD16/8/7+23primaryroles/12artifacts/65536words')
