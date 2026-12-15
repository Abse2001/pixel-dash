# On-target MS clock readback (not performed)

Use the retained new falling-drive image and record its exact SHA, board native4f SHA, fitted GPIO3.3 assembly, instrument/capture time and operator. This is a later bench procedure, not a claim that any board booted. Keep the normal steady720p60 display active; do not change mode, blank/suspend or autosuspend during capture. This image retains automatic S60ms7210 startup.

The actual compiled Linux configuration has CONFIG_DEBUG_FS=y/ALLOW_ALL. Existing tilcdc_drv.c exposes `/sys/kernel/debug/dri/N/regs` through its `tilcdc_regs_show` API; the register table includes `LCDC_RASTER_TIMING_2_REG`, offset0x34. The read callback takes `pm_runtime_get_sync`/`put_sync` around register reads. Therefore this is a driver-supported read operation, not a promise of zero runtime-PM side effects. The helper refuses an already-suspended device and requires an active CRTC; do not use it to wake/enable a display. No /dev/mem access or register writes are required or recommended.

If debugfs is not mounted, an operator can separately mount the kernel debug filesystem (`mount -t debugfs debugfs /sys/kernel/debug`). That is filesystem-state preparation, not a read-only action; the helper does not mount it automatically. If unavailable, stop and preserve the kernel/config/device-tree/dmesg evidence instead of blind MMIO access. List `/sys/kernel/debug/dri/*/name` to identify the entry whose name begins `tilcdc`; never assume minor0. Run:

```
sh capture-clock-registers.sh /sys/kernel/debug/dri/N > /tmp/ms-clock-readback.txt
```

The helper reads existing name/state/runtime status and regs interfaces only. The helper issues no mode-setting, clock-setting, MMIO-write, PM-policy or transmitter-programming command; the driver callback runtime-PM qualification above still applies. Transfer the capture with the board/image/time receipt and check it on the host:

```
python check-clock-capture.py ms-clock-readback.txt
```

Require RasterCtrl bit0 enabled, and `(RASTER_TIMING_2 & 0x03400000)==0x03400000`: IPC22=1, SYNC_EDGE24=1, SYNC_CTRL25=1. Other timing-register bits encode unrelated timings and are not compared with a made-up full-word constant. The old ignored-flags mask0x02000000 must fail. This mask is tied to the current canonical negative pixel/sync launch flags and the reviewed TI TRM semantics; it is not a universal requirement for other modes.

Readback proves register programming at capture time only. It does not prove physical clock edge at the PCB, MS initialization's internal sampling edge, actual VIH/VIL, clock/data skew, or setup/hold at MS pin51 referenced to EP65 and bounded die VSS. Capture physical PCLK/data/EP65 with calibrated probe loading and instrument uncertainty separately; pin52 is D8 externally grounded, not an internal VSS pin. Actual on-target captures remain missing.
