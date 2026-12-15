#!/usr/bin/env python3
"""Check compiled boot artifacts and on-image files; never claim a hardware boot."""
from pathlib import Path
import argparse,hashlib,json,struct,subprocess,tempfile,zlib,shutil
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
o=a.output.resolve();images=o/'images';board=Path(__file__).resolve().parent
checks=[]
def need(ok,msg):
 checks.append(dict(passed=bool(ok),check=msg))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def config(path):
 return dict(line.split('=',1) for line in path.read_text().splitlines() if line and not line.startswith('#') and '=' in line)
def dtb(path):
 data=path.read_bytes();magic,total,off_s,off_str,*_=struct.unpack('>10I',data[:40]);need(magic==0xd00dfeed and total==len(data),'Valid DTB '+path.name)
 strings=data[off_str:];i=off_s;stack=[];nodes={}
 while True:
  token=struct.unpack_from('>I',data,i)[0];i+=4
  if token==1:
   end=data.index(0,i);name=data[i:end].decode();i=(end+4)&~3;stack.append(name);nodes['/'.join(stack) or '/']={}
  elif token==2:stack.pop()
  elif token==3:
   size,key=struct.unpack_from('>II',data,i);i+=8;end=strings.index(0,key);prop=strings[key:end].decode();nodes['/'.join(stack) or '/'][prop]=data[i:i+size];i=(i+size+3)&~3
  elif token==4:pass
  elif token==9:break
  else:raise ValueError('Unknown FDT token')
 return nodes
def compat(nodes,name):return [(path,props) for path,props in nodes.items() if name.encode()+b'\0' in props.get('compatible',b'')]
def val(props,key):return props.get(key,b'').rstrip(b'\0').decode()
def check_patch_series(source,patches,label):
 # Later patches can change a file introduced by an earlier patch. Reverse
 # the complete series in an isolated minimal tree, never the build source.
 with tempfile.TemporaryDirectory(prefix='bsp-patch-review-') as td:
  root=Path(td)
  for patch in patches:
   for line in patch.read_text().splitlines():
    if not line.startswith('+++ b/'):continue
    rel=Path(line[6:].split('\t',1)[0]);assert not rel.is_absolute() and '..' not in rel.parts
    original=source/rel
    if original.is_file():
     target=root/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(original,target)
  for patch in reversed(patches):
   result=subprocess.run(['patch','-R','--batch','--no-backup-if-mismatch','-p1','-i',str(patch)],cwd=root,capture_output=True)
   need(result.returncode==0,'Compiled '+label+' source contains exact series step '+patch.name)
try:
 kdir=next((o/'build').glob('linux-6.12.117'));udir=next((o/'build').glob('uboot-2025.01'))
 k=config(kdir/'.config');u=config(udir/'.config')
 check_patch_series(udir,sorted((board/'patches/uboot').glob('*.patch')),'U-Boot')
 check_patch_series(kdir,sorted((board/'patches/linux').glob('*.patch')),'Linux')
 early=(udir/'board/abse/am3354_cm4/board.c').read_text()
 need('{OFFSET(gpmc_a11), MODE(7) | RXACTIVE | PULLUP_EN}' in early and early.count('configure_module_pin_mux(video_oe_mux);')==2,'Early U-Boot request pad mux/receiver/pull-up initialized explicitly')
 need(early.index('configure_module_pin_mux(video_oe_mux);')<early.index('configure_module_pin_mux(uart_mux);'),'Video request pad bias precedes console mux; GPIO direction not inferred')
 need((udir/'arch/arm/dts/am3354-cm4.dts').read_bytes()==(board/'board/dts/ti/omap/am3354-cm4.dts').read_bytes(),'Both firmware stages use the canonical board DTS')
 plan=json.loads((board.parents[1]/'source/pipeline/module/plan.json').read_text())
 straps={int(part['name'][9:]):part for part in plan['parts'] if part['name'].startswith('R_SYSBOOT')}
 need(len(straps)==16 and all(part['part']=='R1K8_0201' for part in straps.values()),'All sixteen physical SYSBOOT resistors present')
 value=sum((part['nets']['pin2']=='GPIO_IO')<<bit for bit,part in straps.items())
 need(value==0x4017,'Physical SYSBOOT 0x4017: 24 MHz, MMC0/SPI0/UART0/USB0')
 for name in ['SOC_AM33XX','HIGHMEM','DEVTMPFS','SERIAL_8250_OMAP','I2C_OMAP','MFD_TPS65217','REGULATOR_TPS65217','MMC_SDHCI','MMC_SDHCI_PLTFM','MMC_SDHCI_OMAP','EXT4_FS','NOP_USB_XCEIV','AM335X_PHY_USB','USB_MUSB_DSPS','USB_MUSB_GADGET','I2C_GPIO','DRM','DRM_TILCDC','DRM_PANEL_SIMPLE','DRM_FBDEV_EMULATION']:
  need(k.get('CONFIG_'+name)=='y','Built-in Linux '+name)
 need(k.get('CONFIG_GPIOLIB')=='y','Built-in GPIO descriptor API for optional video request')
 nm=next(iter(sorted((o/'host/bin').glob('*-nm'))))
 for name,expected in [('tilcdc_drv.o',['devm_gpiod_get_optional','gpiod_direction_output','gpiod_is_active_low','gpiod_set_value_cansleep']),('tilcdc_crtc.o',['gpiod_set_value_cansleep','cancel_work_sync'])]:
  obj=kdir/'drivers/gpu/drm/tilcdc'/name
  symbols=subprocess.run([str(nm),'-u',str(obj)],capture_output=True,text=True)
  need(symbols.returncode==0 and all(symbol in symbols.stdout.split() for symbol in expected),'Compiled '+name+' contains optional request and cleanup calls')
 lifecycle=images/'video-lifecycle-check'
 tested=subprocess.run(['python3',str(board/'tests/check-video-lifecycle.py'),'--linux',str(kdir),'--output',str(lifecycle)],capture_output=True,text=True)
 need(tested.returncode==0,'Exact compiled Linux video-request lifecycle harness passes')
 if tested.returncode==0:
  result=json.loads((lifecycle/'lifecycle-result.json').read_text())
  need(result['casesPassed']==20 and len(result['negativeControls'])==3 and all(row['rejected'] for row in result['negativeControls']),'Twenty lifecycle cases and three semantic negative controls')
 need(k.get('CONFIG_USB_ETH')=='m' and k.get('CONFIG_USB_ETH_RNDIS')=='y','USB Ethernet/RNDIS module included')
 need(k.get('CONFIG_CPU_FREQ')!='y' and k.get('CONFIG_SUSPEND')!='y','Initial CPU clock remains 600 MHz; suspend disabled')
 for name in ['TARGET_AM3354_CM4','SPL_SYS_DCACHE_OFF','SPL_OF_CONTROL','SPL_MMC','OMAP_SERIAL','SPL_DM_SERIAL','SPL_FS_FAT','SPL_USB_ETHER','SPL_YMODEM_SUPPORT','CMD_BOOTZ','CMD_USB_MASS_STORAGE','USB_FUNCTION_MASS_STORAGE','CMD_DFU','DFU_OVER_USB','USB_GADGET_DOWNLOAD']:
  need(u.get('CONFIG_'+name)=='y','U-Boot '+name)
 need(u.get('CONFIG_TI_I2C_BOARD_DETECT')!='y' and u.get('CONFIG_SPL_NAND_SUPPORT')!='y','No board EEPROM or NAND fallback')
 need(u.get('CONFIG_SPL_OF_CONTROL')=='y' and u.get('CONFIG_USB_MUSB_HOST')!='y','Only USB0 peripheral enabled')
 spl=(udir/'spl/u-boot-spl.bin').read_bytes();need((images/'u-boot-spl.bin').read_bytes()==spl,'Bare SPL recovery image installed');mlo=(images/'MLO').read_bytes()
 need(len(spl)<=int(u['CONFIG_SPL_MAX_SIZE'],0),'SPL fits AM335x ROM SRAM download area')
 # OMAP MLO may contain a 512-byte configuration header before its GP header.
 headers=[i for i in (0,512) if len(mlo)>=i+8 and struct.unpack_from('<II',mlo,i)==(len(spl)+8,0x402f0400)]
 need(len(headers)==1 and mlo[headers[0]+8:]==spl,'MLO load address/size and bare recovery SPL match exactly')
 ub=(images/'u-boot.img').read_bytes();magic,hcrc,stamp,size,load,entry,dcrc=struct.unpack('>7I',ub[:28]);header=bytearray(ub[:64]);header[4:8]=b'\0'*4
 need(magic==0x27051956 and zlib.crc32(header)==hcrc and len(ub)==size+64 and zlib.crc32(ub[64:])==dcrc,'U-Boot legacy image header and payload CRCs')
 need((kdir/'arch/arm/boot/dts/ti/omap/am3354-cm4.dts').read_bytes()==(board/'board/dts/ti/omap/am3354-cm4.dts').read_bytes(),'Linux compiled DTS source matches canonical board description')
 need('sdhci_omap_probe' in (kdir/'System.map').read_text(),'Linked Linux kernel contains TI SDHCI driver')
 need(sha(images/'zImage')==sha(kdir/'arch/arm/boot/zImage'),'Installed zImage matches compiled kernel')
 z=(images/'zImage').read_bytes();need(struct.unpack_from('<I',z,0x24)[0]==0x016f2818,'ARM Linux zImage header')
 for path in [images/'am3354-cm4.dtb',udir/'u-boot.dtb',udir/'spl/u-boot-spl.dtb']:
  nodes=dtb(path)
  root=nodes['/'];need(b'abse,am3354-cm4\0' in root['compatible'],'Board identity '+path.name)
  need(not any('video-enable-gpios' in props for props in nodes.values()),'Diagnostic DTB has no video-enable opt-in '+path.name)
  serial=compat(nodes,'ti,am3352-uart');mmc=compat(nodes,'ti,omap4-hsmmc')+compat(nodes,'ti,am335-sdhci');usb=compat(nodes,'ti,musb-am33xx')
  need(any(val(props,'status')=='okay' for _,props in serial),'UART0 retained '+path.name)
  good=[props for _,props in mmc if val(props,'status')=='okay'];need(len(good)==1,'Exactly one enabled SD controller '+path.name)
  need(good[0]['bus-width']==struct.pack('>I',4) and good[0]['max-frequency']==struct.pack('>I',25000000) and all(key in good[0] for key in ['broken-cd','disable-wp','no-1-8-v']),'SD fixed 3.3 V / 4-bit / 25 MHz; no unwired CD/WP '+path.name)
  good=[props for _,props in usb if val(props,'status')=='okay'];need(len(good)==1 and val(good[0],'dr_mode')=='peripheral','Only USB0 device mode '+path.name)
  need(any(props.get('reg')==struct.pack('>I',0x24) and val(props,'status')!='disabled' for _,props in compat(nodes,'ti,tps65217')) or path.parent.name=='spl','PMIC at I2C0 0x24 '+path.name)
  if path==images/'am3354-cm4.dtb':
   need(nodes['/memory@80000000']['reg']==struct.pack('>II',0x80000000,0x40000000),'Linux memory geometry 1 GiB at 0x80000000')
   regulators=[props for path,props in nodes.items() if '/regulators/' in path]
   need(len(regulators)==7 and all('regulator-always-on' in props for props in regulators),'All seven PMIC rails remain enabled')
   lcdc=compat(nodes,'ti,am33xx-tilcdc');need(len(lcdc)==1 and val(lcdc[0][1],'status')=='okay' and val(lcdc[0][1],'blue-and-red-wiring')=='straight','LCD controller enabled for isolated ADV7513 VGA RGB565')
   if len(lcdc)==1:
    pins=next(props for props in nodes.values() if props.get('phandle')==lcdc[0][1]['pinctrl-0'])
    entries=list(struct.iter_unpack('>3I',pins['pinctrl-single,pins']))
    fast_lcd_data_offsets={0xc4,0xc8,0xd4}  # LCD_DATA9, LCD_DATA10, LCD_DATA13
    expected_offsets=set(range(0xa0,0xf0,4))
    need(len(entries)==20 and {offset for offset,_,_ in entries}==expected_offsets
         and all(mux==0 and bool(config & 0x40)==(offset not in fast_lcd_data_offsets)
                 for offset,config,mux in entries),
         'LCD pinmux uses fast slew on DATA9/10/13 and slow slew on the remaining RGB565 and timing pins')
   need(not compat(nodes,'panel-dpi'),'Old MS7210 panel removed')
   adv=compat(nodes,'adi,adv7513');need(len(adv)==1 and adv[0][1].get('reg')==struct.pack('>I',0x39),'Actual ADV7513 bridge at I2C address 0x39')
   need('abse,rgb565-only' in lcdc[0][1] and 'abse,invert-pixel-clock' in lcdc[0][1],'Compiled DTB constrains physical RGB565-only bus')
   need(lcdc[0][1].get('max-pixelclock')==struct.pack('>I',25175),'Linux tilcdc pixel clock capped at 25.175 MHz')
   buses=compat(nodes,'i2c-gpio');need(len(buses)==1,'One GPIO HDMI control bus')
   if len(buses)==1:
    bus=buses[0][1];sda=struct.unpack('>3I',bus['sda-gpios']);scl=struct.unpack('>3I',bus['scl-gpios'])
    need(sda[0]==scl[0] and sda[1:]==(5,6) and scl[1:]==(1,6),'HDMI open-drain I2C wiring unchanged')
    gpio=next(props for props in nodes.values() if props.get('phandle')==struct.pack('>I',sda[0]));names=gpio['gpio-line-names'].split(b'\0')
    need(names[27]==b'ADV_VIDEO_OE_N','Isolated video enable line accurately named')
    pins=next(props for props in nodes.values() if props.get('phandle')==bus['pinctrl-0']);entries=list(struct.iter_unpack('>3I',pins['pinctrl-single,pins']))
    need((0x6c,0x30,7) in entries,'Video OE is input with pull-up, not old reset pull-down')
    need(not any('/gpio-hog' in path or ('gpio-hog' in props) for path,props in nodes.items()),'No early GPIO hog can enable video')
   ddr=next(props for props in regulators if val(props,'regulator-name')=='vdds-ddr');need(ddr['regulator-min-microvolt']==struct.pack('>I',1350000) and ddr['regulator-max-microvolt']==struct.pack('>I',1350000),'TPS65217D DDR rail remains 1.35 V')
 image=images/'sdcard.img'
 with image.open('rb') as f:
  sector=f.read(512);need(sector[-2:]==b'\x55\xaa','MBR signature')
  parts=[]
  for i in range(2):
   row=sector[446+i*16:462+i*16];start,size=struct.unpack('<II',row[8:]);parts.append((row[4],start*512,size*512,row[0]))
  f.seek(parts[0][1]);bpb=f.read(512)
  need(struct.unpack_from('<H',bpb,11)[0]==512 and struct.unpack_from('<H',bpb,17)[0]==0 and struct.unpack_from('<H',bpb,22)[0]==0 and bpb[82:90]==b'FAT32   ','Boot filesystem is explicit FAT32, matching MBR type')
  sectors=struct.unpack_from('<I',bpb,32)[0];reserved=struct.unpack_from('<H',bpb,14)[0];fat_sectors=struct.unpack_from('<I',bpb,36)[0]
  need((sectors-reserved-bpb[16]*fat_sectors)//bpb[13]>=65525,'FAT32 has a valid cluster count for ROM')
  need(parts[0][0]==0x0c and parts[0][1]==1048576 and parts[0][3]==0x80 and parts[1][0]==0x83,'Bootable FAT partition1, ext4 partition2, 1 MiB alignment')
  for (_,start,size,_),name in zip(parts,['boot.vfat','rootfs.ext4']):
   raw=(images/name).read_bytes();f.seek(start);need(len(raw)<=size and f.read(len(raw))==raw,'Whole on-card '+name+' matches built filesystem')
 with tempfile.TemporaryDirectory() as td:
  for name in ['MLO','u-boot.img','zImage','am3354-cm4.dtb']:
   target=Path(td)/name
   subprocess.run([str(o/'host/bin/mcopy'),'-i',str(image)+'@@1048576','::'+name,str(target)],check=True,capture_output=True)
   need(sha(target)==sha(images/name),'FAT contains exact '+name)
 root=o/'target';need(any(line.startswith('ttyS0::respawn:') for line in (root/'etc/inittab').read_text().splitlines()),'Active rootfs UART0 login')
 debugfs=o/'host/sbin/debugfs'
 for name in ['etc/inittab','etc/init.d/S40usbnet']:
  actual=subprocess.run([str(debugfs),'-R','cat /'+name,str(images/'rootfs.ext4')],check=True,capture_output=True).stdout
  need(actual==(root/name).read_bytes(),'On-image '+name+' matches finalized rootfs')
 need((root/'etc/init.d/S40usbnet').read_bytes()==(board/'overlay/etc/init.d/S40usbnet').read_bytes(),'USB gadget startup installed')
 need(any((root/'lib/modules').rglob('g_ether.ko*')),'USB Ethernet module installed in rootfs')
 need(all((root/name).exists() for name in ['usr/bin/gpioinfo','usr/bin/memtester','usr/sbin/i2cdetect']),'GPIO/I2C/memory diagnostics installed')
 need(k.get('CONFIG_DRM_I2C_ADV7511')=='y' and k.get('CONFIG_DRM_DISPLAY_CONNECTOR')=='y','ADV7513 upstream DRM bridge and output connector built in')
 need('adv7511_probe' in (kdir/'System.map').read_text(),'Linked kernel contains actual ADV7511/13 driver')
 need(not (root/'usr/sbin/ms7210-init').exists() and not (root/'etc/init.d/S60ms7210').exists(),'Old MS7210 init absent from variant rootfs')
 need((root/'etc/adv7513-qualification-hold').read_bytes()==(board/'overlay/etc/adv7513-qualification-hold').read_bytes(),'Explicit disabled-output qualification hold installed')
 for name in ['etc/adv7513-qualification-hold']:
  actual=subprocess.run([str(debugfs),'-R','cat /'+name,str(images/'rootfs.ext4')],check=True,capture_output=True).stdout
  need(actual==(root/name).read_bytes(),'On-image ADV hold file matches source')
 for name in ['usr/sbin/ms7210-init','etc/init.d/S60ms7210']:
  actual=subprocess.run([str(debugfs),'-R','stat /'+name,str(images/'rootfs.ext4')],capture_output=True)
  need(b'File not found' in actual.stderr,'Old MS7210 init absent on image: '+name)

except Exception as exc:
 if not checks or checks[-1]['passed']:checks.append(dict(passed=False,check=str(exc)))
passed=all(x['passed'] for x in checks)
files={x.name:dict(bytes=x.stat().st_size,sha256=sha(x)) for x in images.iterdir() if x.is_file() and x.name in ['MLO','u-boot.img','zImage','am3354-cm4.dtb','sdcard.img','rootfs.ext4','u-boot-spl.bin']}
source_hashes={str(path.relative_to(board)):sha(path) for path in board.rglob('*') if path.is_file() and '__pycache__' not in path.parts}
report=dict(passed=passed,sourceFilesSha256=source_hashes,scope='ADV7513 isolated-VGA diagnostic BSP, outputs disabled; cross-build/static validation only; not a hardware boot',hardwareBootTested=False,ddrPhyCalibrated=False,productionQualified=False,checks=checks,artifacts=files,checkerSha256=sha(Path(__file__)))
(images/'bsp-validation.json').write_text(json.dumps(report,indent=2)+'\n')
for c in checks:print(('PASS ' if c['passed'] else 'FAIL ')+c['check'])
raise SystemExit(0 if passed else 1)
