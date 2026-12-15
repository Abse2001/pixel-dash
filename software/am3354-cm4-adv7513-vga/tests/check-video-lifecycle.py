#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Compile and exercise exact patched C functions with fault-injecting kernel stubs.
This tests call ordering and logical GPIO intent, not physical pins or a hardware boot.
"""
import argparse,pathlib,subprocess,hashlib,json,re,resource
p=argparse.ArgumentParser();p.add_argument('--linux',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=True);base=a.linux/'drivers/gpu/drm/tilcdc'
def extract(file,name):
 s=(base/file).read_text();match=re.search(r'(?m)^(?:static )?'+('int' if name=='tilcdc_video_init' else 'void')+r' '+name+r'\([^;]*?\)\s*\{',s);assert match,name;start=match.start();brace=match.end()-1;depth=1;i=brace+1
 while depth:
  depth+=(s[i]=='{')-(s[i]=='}');i+=1
 return s[start:i]+'\n'
functions={name:extract(file,name) for file,name in [('tilcdc_drv.c','tilcdc_video_disable'),('tilcdc_drv.c','tilcdc_video_init'),('tilcdc_crtc.c','tilcdc_crtc_enable'),('tilcdc_crtc.c','tilcdc_crtc_off'),('tilcdc_crtc.c','tilcdc_crtc_shutdown'),('tilcdc_crtc.c','tilcdc_crtc_destroy')]}
stubs=r'''
/* SPDX-License-Identifier: GPL-2.0-only
 * Exact function bodies below originate in Linux tilcdc (TI/Rob Clark), with
 * the board patch applied. Stubs model API contracts, not actual hardware.
 */
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <assert.h>
#include <errno.h>
struct gpio_desc { bool active_low, output; int physical; } gpio;
struct tilcdc_drm_private { struct gpio_desc *video_enable; void *wq; } priv;
struct device { int unused; } device;
struct drm_device { struct tilcdc_drm_private *dev_private; struct device *dev; int event_lock; } dev;
struct drm_crtc_state { void *event; } state;
struct drm_crtc { struct drm_device *dev; struct drm_crtc_state *state; void *port; };
struct tilcdc_crtc { struct drm_crtc base; int enable_lock,irq_lock,frame_done_wq,recover_work; bool enabled,shutdown,frame_done; long last_vblank; } crtc;
static const char *events[256]; static int n, mode, direction_error, action_error, pm_error, refs, frame_ok;
static int pending_recovery, gpio_error_value, gpio_error_remaining;
static void tilcdc_crtc_enable(struct drm_crtc *);
static void tilcdc_crtc_off(struct drm_crtc *,bool);
static void (*cleanup_action)(void *);static void *cleanup_data;
static void event(const char *s){assert(n<256);events[n++]=s;}
static int indexof(const char *s){for(int i=0;i<n;i++)if(!strcmp(events[i],s))return i;return -1;}
static int count(const char *s){int x=0;for(int i=0;i<n;i++)x+=!strcmp(events[i],s);return x;}
#define GPIOD_IN 1
#define IS_ERR(p) ((intptr_t)(p)<0)
#define PTR_ERR(p) ((int)(intptr_t)(p))
static struct gpio_desc *devm_gpiod_get_optional(struct device *d,const char *s,int flags){(void)d;assert(!strcmp(s,"video-enable")&&flags==GPIOD_IN);event("input");if(mode==3)return (void *)(intptr_t)-517;if(mode==0)return NULL;gpio.output=false;gpio.physical=1;return &gpio;}
static bool gpiod_is_active_low(struct gpio_desc *g){event("polarity");return g->active_low;}
static int gpiod_direction_output(struct gpio_desc *g,int value){event("direction");assert(g->active_low&&value==0);if(direction_error)return direction_error;g->output=true;g->physical=1;return 0;}
static int gpiod_set_value_cansleep(struct gpio_desc *g,int value){assert(g&&g->active_low&&g->output);event(value?"on":"off");if(gpio_error_remaining&&gpio_error_value==value){gpio_error_remaining--;return -EIO;}g->physical=!value;return 0;}
static int dev_err_probe(struct device *d,int err,const char *msg){(void)d;(void)msg;event("probe_error");return err;}
static int devm_add_action_or_reset(struct device *d,void (*fn)(void*),void *data){(void)d;event("managed_action");if(action_error){fn(data);return action_error;}cleanup_action=fn;cleanup_data=data;return 0;}
static void mutex_lock(int *m){assert(!*m);*m=1;}
static void mutex_unlock(int *m){assert(*m);*m=0;}
static int pm_runtime_resume_and_get(struct device *d){(void)d;event("power_get");if(pm_error)return pm_error;refs++;return 0;}
static void pm_runtime_put_sync(struct device *d){(void)d;event("power_put");assert(refs>0);refs--;}
#define to_tilcdc_crtc(c) ((struct tilcdc_crtc *)(c))
static void reset(struct drm_crtc *c){(void)c;event("reset");}
static void tilcdc_crtc_set_mode(struct drm_crtc *c){(void)c;event("mode");}
static void tilcdc_crtc_enable_irqs(struct drm_device *d){(void)d;event("irqs_on");}
static void tilcdc_crtc_disable_irqs(struct drm_device *d){(void)d;event("irqs_off");}
#define LCDC_DMA_CTRL_REG 1
#define LCDC_RASTER_CTRL_REG 2
#define LCDC_DUAL_FRAME_BUFFER_ENABLE 4
#define LCDC_PALETTE_LOAD_MODE(x) (x)
#define DATA_ONLY 8
#define LCDC_PALETTE_LOAD_MODE_MASK 16
#define LCDC_RASTER_ENABLE 32
static void tilcdc_clear(struct drm_device *d,int reg,int bits){(void)d;(void)bits;event(reg==LCDC_RASTER_CTRL_REG?"raster_stop":"dma_config");}
static void tilcdc_write_mask(struct drm_device *d,int reg,int value,int mask){(void)d;(void)reg;(void)value;(void)mask;event("raster_config");}
static void tilcdc_set(struct drm_device *d,int reg,int value){(void)d;assert(reg==LCDC_RASTER_CTRL_REG&&value==LCDC_RASTER_ENABLE);event("raster_start");}
#define spin_lock_irqsave(lock,flags) do { (void)(lock);(flags)=0; } while(0)
#define spin_unlock_irqrestore(lock,flags) do { (void)(lock);(void)(flags); } while(0)
#define spin_lock_irq(lock) ((void)(lock))
#define spin_unlock_irq(lock) ((void)(lock))
static long ktime_get(void){return 1;}
static void drm_crtc_vblank_on(struct drm_crtc *c){(void)c;event("vblank_on");}
static void drm_crtc_vblank_off(struct drm_crtc *c){(void)c;event("vblank_off");}
static int fake_wait(void){event("frame_wait");return frame_ok;}
#define wait_event_timeout(wq,condition,timeout) fake_wait()
#define msecs_to_jiffies(x) (x)
#define dev_err(d,fmt,...) event("runtime_error")
#define pr_err(fmt,...) event("cleanup_error")
static void drm_crtc_send_vblank_event(struct drm_crtc *c,void *e){(void)c;(void)e;event("event_delivered");}
static void cancel_work_sync(int *work){(void)work;assert(crtc.shutdown&&crtc.enable_lock==0);event("cancel_recovery");if(pending_recovery){tilcdc_crtc_enable(&crtc.base);pending_recovery=0;}}
static void flush_workqueue(void *wq){(void)wq;event("flush_private");}
static void of_node_put(void *port){(void)port;event("port_put");}
static void drm_crtc_cleanup(struct drm_crtc *c){(void)c;assert(!pending_recovery&&crtc.shutdown&&refs==0);event("cleanup");}
static void setup(int selected){memset(&gpio,0,sizeof(gpio));memset(&priv,0,sizeof(priv));memset(&crtc,0,sizeof(crtc));memset(&state,0,sizeof(state));gpio.active_low=selected!=2;gpio.physical=1;dev.dev_private=&priv;dev.dev=&device;crtc.base.dev=&dev;crtc.base.state=&state;mode=selected;n=0;direction_error=action_error=pm_error=refs=0;frame_ok=1;cleanup_action=NULL;cleanup_data=NULL;pending_recovery=0;gpio_error_value=-1;gpio_error_remaining=0;}
'''
tests=r'''
int main(void){int cases=0;
 setup(1);assert(tilcdc_video_init(&device,&priv)==0);assert(gpio.output&&gpio.physical==1);assert(indexof("input")<indexof("polarity")&&indexof("polarity")<indexof("direction")&&indexof("direction")<indexof("managed_action"));cases++;
 setup(2);assert(tilcdc_video_init(&device,&priv)==-EINVAL);assert(!gpio.output&&gpio.physical==1&&indexof("direction")==-1);cases++;
 setup(3);assert(tilcdc_video_init(&device,&priv)==-517);assert(indexof("direction")==-1);cases++;
 setup(1);direction_error=-EIO;assert(tilcdc_video_init(&device,&priv)==-EIO);assert(!gpio.output&&indexof("managed_action")==-1);cases++;
 setup(1);action_error=-ENOMEM;assert(tilcdc_video_init(&device,&priv)==-ENOMEM);assert(gpio.physical==1&&count("off")==1);cases++;
 setup(1);assert(!tilcdc_video_init(&device,&priv));n=0;tilcdc_crtc_enable(&crtc.base);assert(crtc.enabled&&gpio.physical==0&&refs==1);assert(indexof("off")<indexof("power_get")&&indexof("mode")<indexof("raster_start")&&indexof("raster_start")<indexof("vblank_on")&&indexof("vblank_on")<indexof("on"));assert(crtc.enable_lock==0);cases++;
 n=0;tilcdc_crtc_enable(&crtc.base);assert(n==0&&refs==1);cases++;
 n=0;state.event=&state;tilcdc_crtc_off(&crtc.base,false);assert(!crtc.enabled&&gpio.physical==1&&refs==0&&state.event==NULL);assert(indexof("off")<indexof("raster_stop")&&indexof("raster_stop")<indexof("power_put"));assert(crtc.enable_lock==0);cases++;
 n=0;tilcdc_crtc_off(&crtc.base,false);assert(count("off")==1&&indexof("power_put")==-1);cases++;
 setup(1);assert(!tilcdc_video_init(&device,&priv));n=0;pm_error=-EIO;tilcdc_crtc_enable(&crtc.base);assert(!crtc.enabled&&gpio.physical==1&&refs==0&&indexof("on")==-1&&indexof("raster_start")==-1&&crtc.enable_lock==0);cases++;
 setup(1);assert(!tilcdc_video_init(&device,&priv));tilcdc_crtc_enable(&crtc.base);n=0;frame_ok=0;tilcdc_crtc_off(&crtc.base,false);assert(!crtc.enabled&&gpio.physical==1&&refs==0&&indexof("runtime_error")>indexof("off"));cases++;
 setup(1);assert(!tilcdc_video_init(&device,&priv));tilcdc_crtc_enable(&crtc.base);n=0;tilcdc_crtc_off(&crtc.base,true);tilcdc_crtc_enable(&crtc.base);assert(crtc.shutdown&&!crtc.enabled&&gpio.physical==1&&indexof("on")==-1);cases++;
 setup(1);assert(!tilcdc_video_init(&device,&priv));tilcdc_crtc_enable(&crtc.base);n=0;assert(cleanup_action);cleanup_action(cleanup_data);assert(gpio.physical==1&&count("off")==1);cases++;
 setup(0);assert(!tilcdc_video_init(&device,&priv));n=0;tilcdc_crtc_enable(&crtc.base);tilcdc_crtc_off(&crtc.base,false);assert(refs==0&&count("on")==0&&count("off")==0);cases++;
 setup(1);assert(!tilcdc_video_init(&device,&priv));tilcdc_crtc_enable(&crtc.base);n=0;pending_recovery=1;tilcdc_crtc_destroy(&crtc.base);assert(gpio.physical==1&&indexof("on")==-1&&indexof("power_put")<indexof("cancel_recovery")&&indexof("cancel_recovery")<indexof("cleanup"));cases++;
 setup(1);assert(!tilcdc_video_init(&device,&priv));n=0;pending_recovery=1;tilcdc_crtc_destroy(&crtc.base);assert(gpio.physical==1&&refs==0&&count("on")==0&&indexof("cancel_recovery")<indexof("cleanup"));cases++;
 setup(1);assert(!tilcdc_video_init(&device,&priv));n=0;gpio_error_value=0;gpio_error_remaining=1;tilcdc_crtc_enable(&crtc.base);assert(!crtc.enabled&&refs==0&&gpio.physical==1&&indexof("power_get")==-1&&indexof("on")==-1);cases++;
 setup(1);assert(!tilcdc_video_init(&device,&priv));n=0;gpio_error_value=1;gpio_error_remaining=1;tilcdc_crtc_enable(&crtc.base);assert(!crtc.enabled&&refs==0&&gpio.physical==1&&indexof("runtime_error")>indexof("on")&&indexof("power_put")>indexof("on"));cases++;
 setup(1);assert(!tilcdc_video_init(&device,&priv));tilcdc_crtc_enable(&crtc.base);n=0;gpio_error_value=0;gpio_error_remaining=1;tilcdc_crtc_off(&crtc.base,false);assert(!crtc.enabled&&refs==0&&gpio.physical==0&&indexof("runtime_error")>indexof("off"));cleanup_action(cleanup_data);assert(gpio.physical==1);cases++;
 setup(1);assert(!tilcdc_video_init(&device,&priv));tilcdc_crtc_enable(&crtc.base);n=0;gpio_error_value=0;gpio_error_remaining=1;cleanup_action(cleanup_data);assert(gpio.physical==0&&indexof("cleanup_error")>indexof("off"));cases++;
 printf("{\"casesPassed\":%d,\"failed\":0}\n",cases);return 0;}
'''
source=stubs+'\n'.join(functions.values())+tests;cfile=a.output/'lifecycle-harness.c';binary=a.output/'lifecycle-harness';cfile.write_text(source);command=['cc','-std=c11','-Wall','-Wextra','-Werror','-O2',str(cfile),'-o',str(binary)];build=subprocess.run(command,capture_output=True,text=True);assert build.returncode==0,build.stdout+build.stderr
run=subprocess.run([str(binary)],capture_output=True,text=True);assert run.returncode==0,run.stdout+run.stderr;result=json.loads(run.stdout);assert result['casesPassed']==20
resource.setrlimit(resource.RLIMIT_CORE,(0,0))
mutations={}
mutations['wrong-active-polarity']=dict(functions,tilcdc_video_init=functions['tilcdc_video_init'].replace('if (!gpiod_is_active_low(priv->video_enable))','if (gpiod_is_active_low(priv->video_enable))'))
mutations['disabled-value-used-for-enable']=dict(functions,tilcdc_crtc_enable=functions['tilcdc_crtc_enable'].replace('gpiod_set_value_cansleep(priv->video_enable, 1)','gpiod_set_value_cansleep(priv->video_enable, 0)'))
destroy=functions['tilcdc_crtc_destroy'];line='\tcancel_work_sync(&tilcdc_crtc->recover_work);';assert destroy.count(line)==1;destroy=destroy.replace(line,'').replace('\tdrm_crtc_cleanup(crtc);','\tdrm_crtc_cleanup(crtc);\n'+line);mutations['recovery-cancelled-after-cleanup']=dict(functions,tilcdc_crtc_destroy=destroy)
negative=[]
for name,changed in mutations.items():
 text=stubs+'\n'.join(changed.values())+tests;path=a.output/(name+'.c');binary=a.output/name;path.write_text(text);build=subprocess.run(['cc','-std=c11','-Wall','-Wextra','-Werror','-O2',str(path),'-o',str(binary)],capture_output=True,text=True);assert build.returncode==0,build.stderr;run=subprocess.run([str(binary)],capture_output=True,text=True);assert run.returncode!=0,'Mutation escaped: '+name;negative.append(dict(name=name,compiled=True,exitCode=run.returncode,rejected=True))
result['negativeControls']=negative
result.update(scope=__doc__,testScriptSha256=hashlib.sha256(pathlib.Path(__file__).read_bytes()).hexdigest(),sourceFilesSha256={n:hashlib.sha256((base/n).read_bytes()).hexdigest() for n in ['tilcdc_drv.c','tilcdc_crtc.c']},extractedFunctionSha256={n:hashlib.sha256(s.encode()).hexdigest() for n,s in functions.items()},generatedHarnessSha256=hashlib.sha256(source.encode()).hexdigest(),compilerVersion=subprocess.run(['cc','--version'],capture_output=True,text=True).stdout.splitlines()[0],physicalPinTested=False,hardwareBooted=False);(a.output/'lifecycle-result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
