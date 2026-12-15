#!/usr/bin/env python3
"""Independent exact-source lifecycle/order review; no hardware, kernel-build or interlock approval."""
import argparse,hashlib,json,re
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
def function(text,name):
 m=re.search(r'(?:static\s+)?\w+\s+'+re.escape(name)+r'\([^;{]*\)\s*\{',text)
 if not m:raise ValueError('Function missing: '+name)
 i=text.index('{',m.start());depth=1;j=i+1
 while depth:
  depth+=(text[j]=='{')-(text[j]=='}');j+=1
 return text[m.start():j]
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--variant',type=Path,required=True);p.add_argument('--stage',type=Path,required=True);p.add_argument('--linux',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args();here=Path(__file__).resolve().parent;contract=json.loads((here/'reviewed-inputs.json').read_bytes());roots={'variant':a.variant,'stage':a.stage,'linux':a.linux};texts={};hashes={}
 for name,expected in contract['inputsSha256'].items():
  prefix,relative=name.split('/',1);b=(roots[prefix]/relative).read_bytes();hashes[name]=sha(b)
  if hashes[name]!=expected:raise ValueError('Reviewed input changed: '+name)
  texts[name]=b.decode()
 drv=texts['stage/tilcdc_drv.c'];crtc=texts['stage/tilcdc_crtc.c'];checks=[]
 def need(ok,description):checks.append({'check':description,'passed':bool(ok)})
 def order(body,needles):
  try:positions=[body.index(n) for n in needles];return positions==sorted(positions) and len(set(positions))==len(positions)
  except ValueError:return False
 init=function(drv,'tilcdc_video_init');cleanup=function(drv,'tilcdc_video_disable');probe=function(drv,'tilcdc_init');enable=function(crtc,'tilcdc_crtc_enable');off=function(crtc,'tilcdc_crtc_off');destroy=function(crtc,'tilcdc_crtc_destroy');irq=function(crtc,'tilcdc_crtc_irq');fini=function(drv,'tilcdc_fini')
 need('"video-enable", GPIOD_IN' in init,'Optional GPIO initially requested as INPUT, not output')
 need(order(init,['devm_gpiod_get_optional','IS_ERR','!gpiod_is_active_low','gpiod_direction_output','devm_add_action_or_reset']),'Acquisition/error/polarity validation precede inactive output and managed action')
 need(bool(re.search(r'if \(!gpiod_is_active_low\(priv->video_enable\)\)\s*return dev_err_probe',init)),'Wrong polarity returns before any output transition')
 need('gpiod_direction_output(priv->video_enable, 0)' in init,'Initial output is logical inactive0')
 need('if (priv->video_enable)' in init and init.rstrip().endswith('return 0;\n}'),'Absent optional descriptor performs no direction/action call')
 need(order(probe,['devm_kzalloc','tilcdc_video_init','drm_dev_alloc']),'Managed private allocation outlives GPIO/action; action data does not need DRM-device lifetime')
 need('gpiod_set_value_cansleep(priv->video_enable, 0)' in cleanup and 'pr_err(' in cleanup and 'dev_private' not in cleanup,'Managed cleanup requests inactive and reports provider error without dereferencing released DRM device')
 need(order(enable,['tilcdc_crtc->enabled || tilcdc_crtc->shutdown','gpiod_set_value_cansleep(priv->video_enable, 0)','pm_runtime_resume_and_get','reset(crtc)','tilcdc_crtc_set_mode','LCDC_RASTER_ENABLE','spin_unlock_irqrestore','drm_crtc_vblank_on','gpiod_set_value_cansleep(priv->video_enable, 1)']),'Enable guards, inactive request, PM, mode, raster and vblank precede active request outside IRQ spinlock')
 pre_pm=enable[:enable.index('pm_runtime_resume_and_get')];need('if (ret)' in pre_pm and 'mutex_unlock' in pre_pm and 'return;' in pre_pm,'Failed initial inactive request aborts before PM/raster')
 pm_error=enable[enable.index('if (ret < 0)'):enable.index('reset(crtc)')];need('mutex_unlock' in pm_error and 'return;' in pm_error,'PM failure returns with inactive intent and released mutex')
 late=enable[enable.index('gpiod_set_value_cansleep(priv->video_enable, 1)'):];need(order(late,['if (ret)','tilcdc_crtc->enabled = true','mutex_unlock','tilcdc_crtc_off(crtc, false)','return;']),'Active-write failure releases mutex and uses normal off path to unwind raster/IRQ/PM')
 need(order(off,['mutex_lock','gpiod_set_value_cansleep(priv->video_enable, 0)','if (shutdown)','if (!tilcdc_crtc->enabled)','LCDC_RASTER_ENABLE','pm_runtime_put_sync','tilcdc_crtc->enabled = false']) and off.rindex('mutex_unlock')>off.index('tilcdc_crtc->enabled = false'), 'Off requests inactive before repeated-off guard, raster stop and PM release')
 need('if (ret)' in off and 'failed to disable video' in off,'Off reports GPIO provider error; physical deassert is not presumed')
 need(order(destroy,['tilcdc_crtc_shutdown','cancel_work_sync','drm_crtc_cleanup']) and 'flush_workqueue(priv->wq)' in destroy,'Destroy shuts down, joins system recovery, retains private-work flush, then frees CRTC state')
 need('mutex_lock(' not in destroy,'Recovery join occurs outside local enable/modeset locks')
 need('queue_work(system_wq' in irq and 'gpiod_' not in irq,'IRQ defers recovery and never directly calls sleepable GPIO hook')
 need(order(fini,['tilcdc_crtc_shutdown','tilcdc_irq_uninstall','drm_mode_config_cleanup','dev->dev_private = NULL']),'Normal fini removes IRQ before destroy/cancel and keeps private state valid through CRTC cleanup')
 component=texts['linux/drivers/base/component.c'];need('devres_release_group(adev->parent, adev)' in component,'Component master teardown releases the bind devres group after unbind')
 drm_cleanup=function(texts['linux/drivers/gpu/drm/drm_mode_config.c'],'drm_mode_config_cleanup');need('crtc->funcs->destroy(crtc)' in drm_cleanup and 'mutex_lock(' not in drm_cleanup,'Reviewed core cleanup invokes destroy without directly holding a CRTC mutex')
 gpio=function(texts['linux/drivers/gpio/gpiolib.c'],'gpiod_set_value_nocheck');need(order(gpio,['FLAG_ACTIVE_LOW','value = !value','gpiod_set_raw_value_commit']),'Exact gpiolib applies active-low inversion to logical output values')
 need('SRCU_NOTIFIER_HEAD_STATIC(cpufreq_transition_notifier_list)' in texts['linux/drivers/cpufreq/cpufreq.c'],'Clock transition notifier uses SRCU/process-capable context')
 for name in ['variant/board/dts/ti/omap/am3354-cm4.dts','variant/patches/uboot/0001-am3354-cm4-board.patch']:
  source=texts[name];need(not re.search(r'^\+?\s*video-enable-gpios\s*=',source,re.M),name+': diagnostic DTS omits enable property')
  need(bool(re.search(r'AM335X_PIN_GPMC_A11, PIN_INPUT_PULLUP, MUX_MODE7',source)),name+': board OE pin remains GPIO input/pull-up configuration')
 result={'scope':__doc__,'reviewContractSha256':sha((here/'reviewed-inputs.json').read_bytes()),'reviewerSha256':sha(Path(__file__).read_bytes()),'inputsSha256':hashes,'extractedFunctionSha256':{name:sha(body.encode()) for name,body in [('init',init),('managedCleanup',cleanup),('enable',enable),('off',off),('destroy',destroy),('irq',irq),('fini',fini)]},'checks':checks,'sourceReviewChecksPassed':all(x['passed'] for x in checks),'compiledKernelCheckedByThisTool':False,'compiledDtbCheckedByThisTool':False,'earlyBootPadApplicationCheckedByThisTool':False,'physicalPinTested':False,'hardwareInterlockQualified':False,'manufacturingApproval':False,'limitations':['Static order/context checks complement exact-C fault injection; not formal proof or real concurrent execution.','GPIOD_IN itself does not configure bias; board pinctrl/external pull-up and hardware interlock are prerequisites for any future enable property.','Provider errors can leave the physical line asserted; error logs and software requests do not guarantee an electrical state.','Diagnostic property stays omitted. No image, native, power architecture or default-enable adoption is approved.','U-Boot DTS pad definitions alone do not prove early board C mux application or GPIO bank direction; the subsequent early-mux fix is a separate review.']};a.output.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({'sourceReviewChecksPassed':result['sourceReviewChecksPassed'],'checks':len(checks),'failed':[x['check'] for x in checks if not x['passed']],'physicalPinTested':False},indent=2));return not result['sourceReviewChecksPassed']
if __name__=='__main__':raise SystemExit(main())
