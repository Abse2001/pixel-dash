# Samsung 512 MiB prototype adoption

The original routed 55 x 40 mm MS7210 board passes the remotely verifiable **controlled engineering-prototype file checks** with Samsung K4B4G1646E-BYMA / C2940213. The native remains `f7be92ecf61745f554e85f63db266dd3a9e926de6df664dfc36c6575909071fe`: exactly one source part identity changes from the published 1 GiB version; every physical PCB/copper record is identical. No DDR, HDMI or other rerouting was done.

The current default producer and verifier are:

```sh
python handoff/hdmi-55x40/prototype-order/build-single-board.py
python handoff/hdmi-55x40/prototype-order/verify-order.py
```

They now select `samsung512` and produce/read back `prototype-order/single-board-samsung512/MS7210-CM4-55x40-512MB-prototype-order.zip`. Use its Gerber ZIP, BOM and CPL together. The original 1 GiB files remain untouched in `single-board`; reproduce their checks explicitly with `build-single-board.py --ram micron1g --verify-only`.

## Checked on this exact revision

- All 96 physical RAM ball positions/functions checked against Samsung and TI ZCZ manufacturer data; no blocking mismatch. D3/D7 form a supported within-byte data permutation. The initial four-address/reset alarm was a mistaken logical-label interpretation, disproved against the primary CPU ball functions; it did not produce a copper change.
- Retained 0.394 mm copper/1:1 solder mask and 0.276 mm paste apertures pass the documented JLC multilayer LDI / 80 um controlled-prototype process review. Supplier reference-land diameter differs but is not a manufacturer-mandated limit. SPI, reflow and X-ray acceptance remain first-article work.
- Fresh exact-native DFM, drills and NPTH checks pass. Fresh rendered native connectivity has 206 connected nets, zero shorts and zero opens. Independent CAM parsed the actual unchanged production ZIP and passed copper/drill/mask/paste checks against the candidate. The correct pinned HDMI source-plan mapping is SHA256 `5f58d504e6ff0f0edff773d1f81487d8a3fec10a0c3733053cbba008a2cd4973`; an initial attempt with a different plan's aliases was discarded, not waived.
- All 200 requested Samsung static SI cases pass: 90 address/control, 6 clock, 96 write and 8 read. All 50 analytical DDR wire projections match the native. Independent metric/AST/coverage checks and eight completion controls pass. Package/Ron/ramp assumptions, selected transient victims, absent DQS analog and dynamic ODT/PVT scope remain explicit; these are not physical measurements or all-net transient coverage.
- 112 actual static BSP/image checks and compiled source/object/ELF/SPL/MLO readback pass, including 512 MiB capacity, CL6/CWL5, corrected x16 tFAW/tRAS/tRC, safe memory-test range and matching boot files. Use the matching 512 MiB engineering image in this folder, not the old 1 GiB image. Kernel/rootfs remain unchanged MS108; this is not a new complete Buildroot/kernel rebuild.
- The real strict supplier placement exporter executes for the candidate: 264 supplier placements plus one explicit manufacturer/nonpolar exception, zero warnings, all 265 CPL rows byte-identical to the checked rotation-corrected file. New revision/MPN/frame negative controls fail before emitting a CPL.
- The default packager and `verify-order.py` execute the producer, verify the reviews and actual files, and read every outer/inner ZIP member. The original 1 GiB branch also regressed successfully. No generic fabrication regeneration is substituted for the checked archive.

Other circuitry, HDMI routes, clocks, regulators and connectors are physically unchanged; existing conditional whole-board/HDMI evidence retains its original scope. No new full-wave HDMI run or manufactured-stack qualification is claimed for this part-identity change.

## Release scope

These checks support a **protected first engineering prototype**, not production or assembled-hardware approval. Physical DDR calibration/boot/stress, rail and thermal testing, mounted PCLK/TMDS/HDMI performance and ordinary exact-part quantity/placement/handling acceptance remain open. No order, purchase, payment or vendor contact occurred.

The review inputs, source hashes and independent reports are in `release-validation`. Its manifest preserves both corrected primary pin-function arbitration and the final passing source/process checks. The earlier checkpoint README/receipts at commit `e299be2d` remain historical evidence; open file-adoption items there are superseded by this document and the new order readback. Publication is reported separately only after the real registry download has been checked.

Publication is complete: [actual tscircuit download parity and latest-release receipts](tscircuit-publication/). The checked 512 MB release is now latest.
