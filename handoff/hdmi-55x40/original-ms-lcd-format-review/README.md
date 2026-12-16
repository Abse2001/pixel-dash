# Original4f LCD wiring and actual MS107 framebuffer format

The current default software path is compatible with the16physical LCD data wires. This conclusion follows the real6.12.117 driver/fbdev/raster path, not a DTSbpp comment. No native, source, image,17canonical or42kit input was changed and no new build or EM was run.

## Physical primary-bound path

`physical-binding.json` binds all16LCD data nets, eight grounded MS data bits and seven control paths to actual4f source/PCB ports. TI Table4-2's ZCZ column independently matches all23CPU roles. The MS7210B/0 primary's pin table supplies actual data/control numbers; D5 is pin55, so numbering was not assumed contiguous.

- LCD_DATA[4:0]→MS D[7:3] (blue upper5bits).
- LCD_DATA[10:5]→MS D[15:10] (green upper6bits).
- LCD_DATA[15:11]→MS D[23:19] (red upper5bits).
- MS D0/D1/D2/D8/D9/D16/D17/D18 are tied to GND. These are tied-low **data** inputs; pin52/D8 is not an internal die-VSS reference.
- CPU V5/LCD_PCLK→R_LCD_PCLK_SRC→MS pin51; R5/HSYNC→63; U5/VSYNC→64; R6/AC_BIAS_EN(DE)→62.
- CPU V8/GPMC_AD5 in GPIOmode7(gpio1_5)→SDA11; V7/GPMC_AD1 mode7(gpio1_1)→SCL12; V17/GPMC_A11 mode7(gpio1_27)→RSTN33. Actual MS107 GPIO/pinmux/init checks retain their separate evidence.

Source nets differing across a series resistor were not equated: the binding explicitly records the actual allowed resistor path for each signal. It does not confuse shunt/load resistors or capacitors with direct-wire continuity. An exhaustive65536word algebra check confirms the physical bit assignment implements zero-filled RGB565 expansion; red F800→F80000, green07E0→00FC00, blue001F→0000F8, whiteFFFF→F8FCF8. Zero-filled low bits are not full-scale bit replication. This is static bit mapping, not a captured pixel or signal-integrity result.

## Actual kernel path

| Real retained source/artifact | Actual decision |
|---|---|
| MS107 DTB decoded withdtc | LCDC `blue-and-red-wiring="straight"`,74.25MHz timing,negative pixel launch property |
| tilcdc_drv.c | Revision2 `straight` branch selects `{RGB565,BGR888,XBGR8888}` and `bpp=16`; revision1 supports onlyRGB565/bpp16 |
| tilcdc driver probe | Calls `drm_fbdev_dma_setup(ddev,bpp)` with that16 |
| drm_fbdev_dma_setup→drm_fb_helper_prepare | Stores preferred_bpp16 (32is only the no-value default) |
| drm_fb_helper_find_sizes | No existing bootcmd video-bpp override; tries preferred16 and checks it against primary-plane formats |
| drm_driver_color_mode_format16→legacy format16/depth16 | RGB565; RGB565 is present in the actual straight format list |
| drm_fbdev_dma framebuffer allocation | Creates the surface from selected16bpp/depth16; DRM format cpp0=2 |
| tilcdc_crtc mode_set | First clears RasterCtrl24BPP bits25/26; RGB565 case sets neither. TFTbit7 is set; default raster_order0 clearsbit8 |

The retained actual ARM objects for tilcdc_drv/crtc and DRM fbdev/helper, actual linked System.map, configuration and DTB hashes are in `retained-source-object-proof.json`. Three pruned-but-unmodified common DRM helper source files were read from the exact pinned Linux6.12.117 source archive into this analysis directory; compressed copies are included for review. They were not installed into firmware or substituted with ADV code. The actual107validation report remains passing. The already-reviewed clock polarity patch affects timing bits, not this format-selection path.

TI SPRUH73Q13.3.3 points to SPRZ360. The retrieved TI SPRZ360I §3.1.1 p8 distinguishes RGB565 and RGB888 red/blue pin assignment. Current straight wiring and RGB565 default agree; a24-bit mode must not inherit a16-bit conclusion. The MS7210 primary's RGB input table supports D0..D23 roles, but its opaque initialization register sampling/color-mode meanings are not independently guaranteed by this wiring audit. No such meaning was invented.

## Limits and read-only on-target confirmation

The driver still advertises BGR888/XBGR8888 for straight wiring. A direct KMS client can choose a24-bit output path; these16physical wires do not become a24-wire interface. This is a deployment constraint, not proof the current default is wrong. Use RGB565 for this board; do not claim every arbitrary userspace modeset is forced to565. No speculative format-filter patch or image change was applied. The current bootargs have no `video=...-32` override. Actual display/KMS/clock behavior has not been observed on hardware.

During the already-active display bench test, read `/sys/class/graphics/fb0/bits_per_pixel` (expected16) and the existing DRM debug state/framebuffer format (expectedRGB565/RG16 for the active plane). Using the existing read-only tilcdc debugfs register capture, check **RasterCtrl** bits25/26 (`mask0x06000000`) are clear and TFTbit7 set; default ORDERbit8 is clear. This is separate from the **Timing2** polarity mask0x03400000 in the earlier clock readback procedure. Do not confuse the two registers or perform blind MMIO writes. Then measure actual PCLK/data/DE at receiver pin51 relative to proper die-return/EP65 modeling and apply the existing electrical limits; a programmed format is not physical setup/hold or HDMI qualification.
