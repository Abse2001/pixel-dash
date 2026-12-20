# Published MS7210 files and simulation results

The original routed 55 × 40 mm AM3354 + DDR3L / MS7210 board is preserved. This checkpoint adds publication and simulation evidence; it makes no copper or component-position changes.

- Public results dashboard: https://abse-ms7210-simulation-lab-55x40.absesoftwaredev.chatgpt.site/
- Verified checked-download page: https://abse--am3354-ddr3-module-v0-9-4-hdmi-order.tscircuit.app/
- Existing tscircuit project: https://tscircuit.com/abse/am3354-ddr3-module
- Checked order files remain in [prototype-order/single-board](prototype-order/single-board/), unchanged from GitHub `31eff7c764dc04bf3c8745ff1b0b40b8ec220fc9`.

The current public site is the [interactive reference-matched walkthrough](simulation-walkthrough/): animated computed eye diagrams, selectable native board paths, layer filters, corner controls, result bars and the observed blue/gray palette with Inter/Spectral fonts. Its public Site source is `7aa00d0a4d62234f01ce223d25171aa06fcd78b9`. The earlier dashboard source in `simulation-site` remains historical evidence; its old UI-specific checks do not describe this new renderer. All 12 numerical case metrics and four checked order files are unchanged.

## Publication verification

The official CLI published `@tsci/abse.am3354-ddr3-module@0.9.4-hdmi-order` using its supported local-build path: 28 source files and 29 built files uploaded. Earlier cloud attempts were unsuccessful and are historical only. The successful release ID is `198bb42c-c2f8-4644-9dc6-224f9bc90ed6`.

All four actual browser UI downloads—complete order ZIP, Gerber/drill ZIP, BOM and corrected CPL—were byte-compared to the checked GitHub files. All matched. The lossless editable project download also matched the published project SHA-256 `8f109e8c3464fc70c18bbfe02a624396787449f35c7ff4a8c0892aee6e7ee9b3`. This project overlays supplier-aware assembly metadata on original native `4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6`; geometry is unchanged. Use the explicitly checked download page, not the generic regenerated fabrication export.

Reproduction sources, API receipts and actual download parity are in [tscircuit-publication](tscircuit-publication/). The source download preserves the full layout even though the large conventional circuit artifact was omitted from the static build; the standard interactive registry viewer is not the verification path.

## New simulation result

Twelve finite HDMI scenarios completed using the supplied reference engine pinned at `9e5dd2c9f69adb79cf3d21e952516d3d6913d50c`, adapted to this board's actual eight TMDS paths and nominal stack. Four independent ngspice cross-checks agree within approximately 6.0–7.45 mV on the computed steps. Analytical calibration and an independent timing-cursor review are preserved alongside original unmodified reductions. No RK3566/LPDDR4X result is represented as this board's result.

The corrected reference comparisons are favorable under the declared generic driver, receiver, via and ideal-return assumptions. Their approximately 762–1168 mV reference eye heights and 0.993–1.000 UI crossing widths are computed scenarios, not measured MS7210 performance or a pointwise HDMI compliance test. The combined comparison score is width-converted and is explicitly not vertical voltage margin. Real mixed return paths, non-HDMI aggressors, fitted-device guarantees and cable behavior remain limitations. The old −44.76 dB pilot is separate evidence, not superseded by a stronger measured claim.

See [new-board-simulations](new-board-simulations/) for raw evidence and reproduction, and [simulation-walkthrough](simulation-walkthrough/) for current site source, eye-display derivation, deployed revision and 21 live asset checks. The current renderer offers 12 selectable eye/step views derived from the actual stored waveforms. The original four historical lane screens and initial dashboard rendering receipts remain in [simulation-site](simulation-site/). DDR3L evidence remains separate; no new DDR, power, boot or physical test is implied.

## Remaining release boundary

Engineering file checks and hosted byte parity pass. Normal assembly placement/handling preview and live exact-part stock/quantity checks still precede accepting manufacture. Mounted PCLK, power sequencing, regulator temperature, DDR/boot and physical HDMI testing remain unmeasured. This checkpoint does not authorize manufacturing or claim a qualified production release. No order, payment, vendor contact, new quote or merge was performed.
