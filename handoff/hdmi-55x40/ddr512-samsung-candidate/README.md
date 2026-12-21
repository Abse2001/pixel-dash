**Published/latest update:** [Verified 512 MB tscircuit download and receipts](tscircuit-publication/). Version `0.9.8-hdmi-512m-prototype` is latest; actual Gerber/BOM/CPL/outer ZIP and native downloads match GitHub exactly.

**Adoption update:** The 512 MiB controlled-prototype file checks now pass. See [ADOPTION.md](ADOPTION.md) and the [new checked order files](../prototype-order/single-board-samsung512/). The sections below preserve the original pre-adoption checkpoint; their open file-integration items are superseded by the adoption record. Physical qualification remains open.

# In-stock512MiB Samsung candidate — original routed MS7210

**Selected engineering candidate: Samsung K4B4G1646E-BYMA / JLC C2940213,512MiB.** Public JLC stock rechecked2026-12-21 at00:00:25UTC:1,877 displayed, **1,871 available to order**, purchasable flag1. This covers2/10/50/100 plus ordinary attrition; nothing is reserved. Unit chip prices are **$13.5278 / $12.7300 / $11.3510 / $9.4429** respectively, before assembly/shipping/tax. [Live part](https://jlcpcb.com/partdetail/C2940213). The cheaper Winbond quote is out of stock; the Hynix option has only10 and costs more. The comparable commercial Micron512 option costs$14.9377 at100.

This folder is a **separately identified engineering candidate checkpoint**, not a silent replacement of the existing1GiB order release. The checked tscircuit0.9.7 download and original `prototype-order/single-board` files are unchanged and still contain1GiB Micron. No new quote, factory upload, vendor contact, order or payment was performed.

## Exact board and assembly checks

- Candidate native: `native.circuit.json.gz`; decompressed SHA256 `f7be92ecf61745f554e85f63db266dd3a9e926de6df664dfc36c6575909071fe`. Input was the corrected published1GiB native, SHA256 `8f109e8c3464fc70c18bbfe02a624396787449f35c7ff4a8c0892aee6e7ee9b3`.
- Exactly one `source_component` record changed: U_DDR MPN and JLC code. **Every physical PCB record, route, via, pad, hole, layer, placement, HDMI component and other native record is identical.** `component-delta.json` preserves the complete before/after record; `apply-component-delta.py` reproduces the native.
- All96 numbered Samsung supplier pad centers fit the retained layout at270degrees, maximum residual below6e-14mm. The actual published0.0.23 orientation helper and strict supplier exporter executed:264 strict placements, one existing manufacturer/nonpolar exception, zero warnings; **all265 exported CPL rows are byte-identical to the released CPL**, including all previous rotation fixes. Wrong180degree and swappedA1/A2 controls reject. [Executed supplier check](samsung-placement-check.json).
- Samsung Rev1.1 manufacturer pages6/7/8 establish pinmap/body/NC function. Maximum7.6x13.4mm body fits inside the old8.1x14.1mm envelope. Samsung M7 is NC, defined as no internal electrical connection; the external A15 trace can remain without a DRAM input/short. Existing copper is preserved.
- **Land diameters differ:** retained native0.3940048mm versus supplier-reference0.350012mm, for manufacturer balls0.45..0.55mm on0.8mm pitch. Matching centers does not establish identical land/stencil/reflow behavior or a manufacturer-endorsed drop-in. No pad-size or stencil change was made. Normal assembly/process review remains necessary before releasing this new BOM as an order package; no factory acceptance is claimed. The earlier original-Gerber/CAM checks remain evidence of unchanged physical geometry, not new Samsung assembly qualification.

Supplier geometry source: **JLCEDA/EasyEDA Official Library**, [JLCEDA](https://lceda.cn/) / [EasyEDA](https://easyeda.com/). Public CAD endpoint and input digests are recorded; raw supplier dumps and signed URLs are not republished. The primary datasheet was obtained through the JLC product's datasheet link; its SHA256 and reviewed pages are in `selection-and-land-check.json`.

## Firmware and simulation actually completed

**112 static BSP checks pass**, including matching boot FAT contents, image headers/CRCs, memory geometry, memory-test bounds, HDMI clock-polarity controls and all50 MS7210 wire-order writes. The actual U-Boot `make all` entry point ran. Source→object→linkedSPL→bareSPL→MLO checks prove the512MiB settings are compiled, rather than merely editing source beside stale binaries.

The512MiB firmware uses15row bits and `SDRAM_CONFIG=0x61c05332`. Samsung x16 requires tFAW50ns at DDR800; `TIM1=0x0aaae523` corrects the inherited40ns window and gives tRAS37.5ns/tRC52.5ns. OriginalTIM1 is a rejected negative control. Conservative350ns tRFC/360ns tXSNR,3.9us refresh,400MHz clock and1.35V remain. U-Boot/Linux memory nodes are512MiB; default memory-test end is0x9e000000, inside512MiB. Source archive contains the full external-board recipe; do not flash the old1GiB image with this RAM.

The supplied engineering image rebuilds U-Boot and cross-compiles the board DTB; kernel and entire rootfs are byte-identical to MS108. Only the boot FAT is replaced in the pinned SD image. This is **not a fresh whole-kernel/Buildroot rebuild**: the retained Linux build tree is pruned. Six missing DTS headers were recovered from pinnedLinuxv6.12.117, with source URLs/digests recorded. The complete fresh-build recipe is preserved in `samsung512-bsp-source.zip` for a normal build host with severalGiB free. `candidate-image-receipt.json` binds the actual image and unchanged partitions.

**All200 requested static SI cases pass:**90address/control,6clock,96write,8read. All50 analytical DDR wire projections match this exact candidate at1e-8mm quantization. Samsung whole-ball capacitance minima/maxima replace the old TwinDie loads; math, main body, helpers, selection and thresholds are unchanged. Coverage and eight completion controls independently pass. Run took294.3seconds with414MB peakRSS, one numerical thread and bounded disk/memory/output use.

These are5address and4data transient victims, with the stock PRBS/aggressor patterns and declared conditional CPU Ron/ramp/package models. DQS analog, dynamic ODT transitions, calibrated PVT, NC-ball parasitics and physical DDR qualification are not established. HDMI routes/hardware were unchanged; no new HDMI full-wave or physical test is claimed. See `si/completeness.json`, `si/case-contract.json` and `si/adapter-review.json`.

## Reproduce and remaining release work

Native: `python apply-component-delta.py /path/to/published-0.9.7-native.json /tmp/samsung512.json`. The script requires the pinned base digest, exact old record, and unchanged physical records.

Supplier export: install the repository's pinned placement dependencies, then run `python verify-placement.py --native /tmp/samsung512.json --supplier-cad /path/to/C2940213-cad.json --output /tmp/samsung512-placement`. The exact public supplier payload digest is enforced. The producer's sole adaptation is its explicit expected-native digest; strict metadata/angle controls remain intact.

SI replay: use Python withNumPy/SciPy and run `python stage-sim.py /tmp/samsung512-si`, then the printed bounded runner and completion checker. It does not start automatically or edit the frozen source.

BSP: extract `samsung512-bsp-source.zip` and run `software/am3354-cm4/build.sh /absolute/build/work` from the extracted project. This performs the pinned full Buildroot build and board verifier; severalGiB free and standard build prerequisites are required. Existing compiled receipts do not claim a second fresh build happened.

**Still open for the new BOM:** resolve/document retained-land/stencil/reflow acceptance, integrate it into the official order packager, run its readback and release gates on this candidate, and publish/verify the matching tscircuit download. Until then this folder is not the board-to-order link. Existing original1GiB release is preserved. First assembled hardware still requires protected rail/reset/thermal checks, DDR calibration/stress, boot and mountedPCLK/HDMI tests. No physical pass is claimed.
