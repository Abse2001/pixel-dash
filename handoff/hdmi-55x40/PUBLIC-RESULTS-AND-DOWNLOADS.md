# Published original MS7210 files and whole-board results

The original routed 55 × 40 mm AM3354 / DDR3L / MS7210 board is unchanged. This checkpoint expands numerical coverage and the public walkthrough; it makes no copper, chip, position, Gerber, BOM or CPL changes.

- Public results: https://abse-ms7210-simulation-lab-55x40.absesoftwaredev.chatgpt.site/
- Checked board/order downloads: https://abse--am3354-ddr3-module-v0-9-4-hdmi-order.tscircuit.app/
- Existing tscircuit project: https://tscircuit.com/abse/am3354-ddr3-module
- Checked files: [prototype-order/single-board](prototype-order/single-board/).
- New reproducibility, model corrections and reviews: [whole-board-verification](whole-board-verification/).
- Current site source and publication/byte-parity receipts: [simulation-walkthrough](simulation-walkthrough/).

The current public Site is version **7**, source commit `2fc8b13c16b8f6e41718e1ab1ae6e73be749fa08`. Actual browser QA covered the reference-style palette, typography, tooltips, board selection, animated eye playback and DDR controls. All **59** deployed static assets, including the build manifest, byte-match the checked local/GitHub web source. DOM/data checks separately verify all 16 channel views, 528 fresh lazy eyes, 42 DDR study points and source-bound 206-net inventory. No mobile visual test is claimed.

## Numerical coverage

**528 freshly recomputed conditional channel cases** cover DDR3L address/control, clock, read/write data and strobes, masks; configured 25 MHz SD; USB HS connector segment; RGB565/PCLK/sync; GPIO/UART; separate carrier buffer-side segments. Native contact and source/probe/AC-branch checks, finite nonzero output and independent DC plausibility passed. Maximum observed late/DC discrepancy is 0.22705%; this numerical tolerance is not a chip-voltage waiver. Four fresh strict ngspice comparisons differ by 2.32–9.60 mV and retain native full-support output/logs.

The initial 528 batch had an extraction error, so it was withdrawn and every changed netlist was rerun. Actual same-net copper intersections and 42 native signal pours repaired the models without PCB edits. The final reviews distinguish 66 former zero-output paths, 18 additional missing modeled branches and three valid series-RC branch flags. Earlier finite/hash-only admission is not electrical validation.

The page also presents **96 analytic controls/bias cases**, **393 first-order static coupling sensitivities**, **17 scoped power rails** and **110 actual MS108 firmware-entry-point checks**. These counts are separate evidence types, not extra channel passes. Its DDR animation derives 1,218 case/rate points from 174 saved kernels, plotting 42 worst points at seven rates and two write-RTT settings. It performs zero extra channel solves; read cases retain RTT off, and firmware remains 800 MT/s. No physical RAM speed limit is inferred.

Twelve earlier HDMI scenarios and four earlier ngspice comparisons remain separate on the same native. Their corrected generic-I/O reference comparisons are favorable, but are not measured HDMI or pointwise compliance results. The old −44.76 dB pilot is historical finite-model evidence, not full-path HDMI qualification. No RK3566/LPDDR4X result is presented as this board's result.

## Checked tscircuit download parity remains valid

Official CLI release: `@tsci/abse.am3354-ddr3-module@0.9.4-hdmi-order`, release ID `198bb42c-c2f8-4644-9dc6-224f9bc90ed6`. All four actual browser UI downloads previously matched checked GitHub bytes, including supplier-aware rotation fixes. This turn rechecked their immutable local hashes and the original native; none changed.

| File | SHA-256 |
|---|---|
| Complete order ZIP | `f266df373f5094e7bb55c7d493d82028f52f020059695877744adc1657033898` |
| Gerber/drill ZIP | `a0a65c216457c2ce3473b92ef41d4f0a3d0aa509afc3e2fa7924b20cb08b4c0a` |
| BOM | `8cb77f7af9a9923390ce893455de69203a249a5d26a789eace604c856dcf7ce0` |
| Corrected CPL | `ec2708abbc1ae9bd90a39f082cef1db6c0799429355874efed88fdfa6a195de3` |

The published editable project matched SHA `8f109e8c3464fc70c18bbfe02a624396787449f35c7ff4a8c0892aee6e7ee9b3`, an assembly-metadata overlay on native `4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6`. Use the explicitly checked download page; the generic regenerated fabrication export is not the parity-verified route. Details remain in [tscircuit-publication](tscircuit-publication/).

## Release boundary

These are bounded engineering models with nominal material, ideal reference planes and assumed pin behavior. Mounted MS7210 pin-51 timing/thresholds, actual regulator/PDN/thermal/current sharing, oscillator/reset behavior, DDR training/stress, receiver/cable HDMI and hardware boot remain unmeasured. The simultaneous internal 600 mA-per-output stress ledger exceeds the input contacts' necessary 1.8 A ceiling even at ideal buck efficiency; normal workload current is not established by that stress fixture.

This report does **not** declare the board ready to order or qualified for production. Ordinary exact-part quantity/placement acceptance and the residual physical tests remain release requirements. No order, purchase, vendor contact, new quote, merge, force-push or routing/chip redesign was performed.
