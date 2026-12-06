The six-route experiment is not accepted and nothing has been pushed.

The best checked candidate reconnects five display inputs, every supply and ground, with zero native shorts; SYSBOOT14 remains open. Original 998 traces, 871 vias and 1131 pads remain exact. Connectivity is not full preservation or electrical qualification.

A broader read-only audit found cuts to original planes inside the repository's DDR protection box, [-79.0501, 5.85, -45.9501, 31.4] mm. `original-plane-freeze-audit.json` compares actual copper against unchanged production pours. Removing all six long selected routes still leaves 32.8501 mm² changed there. A second diagnostic removed the LCD_DE source connection and via as well, eliminating the entire movable six-net scope. **32.7731 mm² still changes, caused by 13 fixed added objects on nine other nets.** This proves that changing only the authorized six nets cannot restore the protected plane copper. The five-route trial changes 54.9225 mm². Neither passes the original plane-preservation requirement.

This is an actual preservation failure. It does not establish a measured DDR timing failure. No DDR timing baseline or lock was updated.

To restore the saved plane copper, the local scope must also include these 13 added objects on nine additional nets. Original published copper on these nets must stay locked:

| Additional net | Added objects needing reconsideration |
|---|---|
| LCD_PCLK | hdmi_lcd_projection_via_881; LCD_MULTILAYER_LCD_PCLK |
| SYSBOOT3 | LCD_MULTILAYER_SYSBOOT3 |
| SYSBOOT15 | hdmi_lcd_projection_via_897; LCD_MULTILAYER_SYSBOOT15 |
| CM4_3V3 | REPAIR_CM4_3V3_1 |
| GPIO_IO | REPAIR_GPIO_IO_6; REPAIR_GPIO_IO_9; REPAIR_GPIO_IO_11 |
| HDMI0_TX1_P / HDMI0_TX1_N | HDMI_CARRIER_GRID_HDMI0_TX1_P; HDMI_CARRIER_GRID_HDMI0_TX1_N |
| HDMI0_CLK_P / HDMI0_CLK_N | HDMI_CARRIER_GRID_HDMI0_CLK_P; HDMI_CARRIER_GRID_HDMI0_CLK_N |

Proposed next scope: reroute or remove only these added objects as necessary, plus the already authorized six LCD nets. Preserve all original DDR/USB/SD/oscillator traces, vias, pads, protected plane copper and existing timing baselines. Restore original reference copper, regenerate complete native connectivity and physical DRC, recheck HDMI pair geometry and input timing, then perform power analysis. Do not publish or order a candidate failing any required gate.

The repository freeze checker also cannot consume the current diagnostic routes metadata directly (some added rows lack a `vias` field). That is not a passing check; the independent physical plane comparison supplies concrete failure evidence. Final export and the existing checker must both be valid before release.

Independent follow-up: unchanged production passes the repository DDR freeze checker (exit 0). In the five-route trial and complete six-scope ablation, all 998 original traces, 871 original vias and 1131 original pads are exact; all 62 protected signal net lengths have zero geometric delta, with no added hard copper on those protected nets. The 436 saved USB/SD/oscillator reference windows are physically unchanged. These checks do not qualify the DDR-plane cuts or prove full channel SI. See `protected-invariants.json` and `strict-preservation-policy.json`.

Selected-five geometry follow-up: `six-geometry.json` checks exact distances against original hard copper, routing reference guards, supply-boundary constraints, the reserved bootstrap-ground bridge and mutual selected-route clearances. Five selected routes have zero reported geometry issues. The complete six-route result remains false (SYSBOOT14 absent); this does not waive the independent DDR-area plane-preservation failure. No DC, full channel SI, mechanical or software qualification is claimed.
