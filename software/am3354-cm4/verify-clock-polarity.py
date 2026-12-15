#!/usr/bin/env python3
"""Compile the actual tilcdc polarity resolver and test primary-derived register vectors."""
import argparse,hashlib,json,re,subprocess,tempfile
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--kernel-source',type=Path,required=True);p.add_argument('--require-object',action='store_true');a=p.parse_args();k=a.kernel_source
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
source=k/'drivers/gpu/drm/tilcdc/tilcdc_crtc.c';s=source.read_text()
def function(text,name):
 start=text.index('static u32 '+name+'(');left=text.index('{',start);depth=1;right=left+1
 while depth:
  depth+=(text[right]=='{')-(text[right]=='}');right+=1
 return text[start:right]
helper=function(s,'tilcdc_panel_bus_polarity')
if s.count('polarity = tilcdc_panel_bus_polarity(info, bus_flags);')!=1 or 'priv->external_connector->display_info.bus_flags'not in s:raise ValueError('Actual modeset does not consume connector bus flags')
for field,bit in [('INVERT_PIXEL_CLOCK',22),('SYNC_CTRL',25),('SYNC_EDGE',24)]:
 if 'if (polarity & LCDC_'+field+')'not in s:raise ValueError('Resolver output not applied to '+field)
regs=(k/'drivers/gpu/drm/tilcdc/tilcdc_regs.h').read_text();flags=(k/'include/drm/drm_connector.h').read_text();info=(k/'drivers/gpu/drm/tilcdc/tilcdc_drv.h').read_text();left=info.index('struct tilcdc_panel_info {');right=info.index('};',left)+2;info=info[left:right]
definitions=[]
for text,name in [(regs,'LCDC_INVERT_PIXEL_CLOCK'),(regs,'LCDC_SYNC_CTRL'),(regs,'LCDC_SYNC_EDGE'),*( (flags,'DRM_BUS_FLAG_'+x)for x in ['PIXDATA_DRIVE_POSEDGE','PIXDATA_DRIVE_NEGEDGE','SYNC_DRIVE_POSEDGE','SYNC_DRIVE_NEGEDGE'])]:
 match=re.search(r'\b'+name+r'\s*(?:=\s*)?BIT\((\d+)\)',text)
 if not match:raise ValueError('Actual kernel constant missing: '+name)
 definitions.append('#define '+name+' (1u << '+match[1]+')')
prefix='#include <stdint.h>\n#include <stdbool.h>\n#include <stdio.h>\ntypedef uint32_t u32;\n'+'\n'.join(definitions)+'\n'+info+';\n'
vectors='''
struct test { const char *name; bool inv; u32 ctrl, edge, flags, expected; };
static const struct test tests[] = {
 {"MS DT: falling data/sync drive",0,1,0,DRM_BUS_FLAG_PIXDATA_DRIVE_NEGEDGE|DRM_BUS_FLAG_SYNC_DRIVE_NEGEDGE,0x03400000},
 {"Explicit rising replaces legacy falling",1,0,1,DRM_BUS_FLAG_PIXDATA_DRIVE_POSEDGE|DRM_BUS_FLAG_SYNC_DRIVE_POSEDGE,0x02000000},
 {"Falling data/rising sync",0,0,0,DRM_BUS_FLAG_PIXDATA_DRIVE_NEGEDGE|DRM_BUS_FLAG_SYNC_DRIVE_POSEDGE,0x02400000},
 {"Rising data/falling sync",1,0,1,DRM_BUS_FLAG_PIXDATA_DRIVE_POSEDGE|DRM_BUS_FLAG_SYNC_DRIVE_NEGEDGE,0x03000000},
 {"Legacy no flags retains polarity",1,0,1,0,0x01400000},
 {"Legacy default no flags",0,1,0,0,0x02000000},
 {"Only sync override retains pixel",1,0,0,DRM_BUS_FLAG_SYNC_DRIVE_NEGEDGE,0x03400000},
 {"Only pixel override retains sync",1,0,1,DRM_BUS_FLAG_PIXDATA_DRIVE_POSEDGE,0x01000000}
};
int main(void) {
 for (unsigned i=0;i<sizeof(tests)/sizeof(tests[0]);i++) {
  const struct test *t=&tests[i];struct tilcdc_panel_info p={.invert_pxl_clk=t->inv,.sync_ctrl=t->ctrl,.sync_edge=t->edge};
  u32 got=tilcdc_panel_bus_polarity(&p,t->flags);
  if(got!=t->expected){fprintf(stderr,"%s: got%08x expected%08x\\n",t->name,got,t->expected);return 1;}
 }
 puts("PASS eight primary-derived polarity vectors");return 0;
}
'''
with tempfile.TemporaryDirectory(prefix='ms-clock-polarity-')as td:
 d=Path(td)
 def run(body,tag):
  c=d/(tag+'.c');exe=d/tag;c.write_text(prefix+body+'\n'+vectors)
  subprocess.run(['cc','-std=c11','-Wall','-Werror',str(c),'-o',str(exe)],check=True,capture_output=True)
  return subprocess.run([str(exe)],capture_output=True,text=True)
 positive=run(helper,'actual-resolver')
 if positive.returncode:raise ValueError(positive.stderr)
 # The previous bridge decision ignored the flags and used these legacy bits.
 legacy='static u32 tilcdc_panel_bus_polarity(const struct tilcdc_panel_info *info, u32 bus_flags) { (void)bus_flags; return (info->invert_pxl_clk?LCDC_INVERT_PIXEL_CLOCK:0)|(info->sync_ctrl?LCDC_SYNC_CTRL:0)|(info->sync_edge?LCDC_SYNC_EDGE:0); }'
 negative=run(legacy,'previous-decision')
 if negative.returncode!=1 or 'MS DT: falling data/sync drive'not in negative.stderr:raise ValueError('Previous behavior did not fail the intended control')
obj=k/'drivers/gpu/drm/tilcdc/tilcdc_crtc.o'
if a.require_object and(not obj.is_file()or obj.stat().st_mtime_ns<source.stat().st_mtime_ns):raise ValueError('Missing or older compiled tilcdc object')
paths=['drivers/video/of_display_timing.c','drivers/gpu/drm/drm_modes.c','drivers/gpu/drm/panel/panel-simple.c','drivers/gpu/drm/tilcdc/tilcdc_external.c','include/drm/drm_connector.h','drivers/gpu/drm/tilcdc/tilcdc_regs.h']
parser=(k/paths[0]).read_text();convert=(k/paths[1]).read_text();panel=(k/paths[2]).read_text()
for token in ['"pixelclk-active"','DISPLAY_FLAGS_PIXDATA_NEGEDGE','"syncclk-active"','DISPLAY_FLAGS_SYNC_NEGEDGE']:
 if token not in parser:raise ValueError('Actual OF parser lacks '+token)
if 'DRM_BUS_FLAG_PIXDATA_DRIVE_NEGEDGE'not in convert or 'DRM_BUS_FLAG_SYNC_DRIVE_NEGEDGE'not in convert or 'connector->display_info.bus_flags = panel->desc->bus_flags;'not in panel:raise ValueError('Actual parsed flags do not reach connector')
print(json.dumps(dict(passed=True,primaryRegisterVectorsPassed=8,oldIgnoredFlagsNegativeRejected=True,negativeMessage=negative.stderr.strip(),actualResolverSha256=hashlib.sha256(helper.encode()).hexdigest(),driverSourceSha256=sha(source),compiledDriverObjectSha256=sha(obj)if obj.is_file()else None,compiledObjectRequired=a.require_object,sourcePipelineSha256={path:sha(k/path)for path in paths},scope='Actual source resolver compiled/executed on host plus retained compiled-object binding. Not hardware register readback or pin51 electrical qualification.',hardwareTested=False)))
