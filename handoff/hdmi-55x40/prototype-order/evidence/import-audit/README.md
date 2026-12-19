> Historical offline-audit checkpoint. The seven candidate corrections below are now integrated into the actual production CPL by the [new strict rotation exporter](../rotation-fix/README.md). `reference-native-input/` freezes this audit's original raw-native BOM/CPL for reproducible replay.

# Exact JLC/EasyEDA import audit — routed MS7210

**Offline audit complete; complete assembly-order release remains on hold.** The original 55 × 40 mm MS7210 board remains fully routed and unchanged at native SHA-256 `4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6`. This audit demonstrates no required copper repair. The fabrication packet checks pass; a raw native CPL is not an approved factory placement file.

Three independent streams checked all **53 selected MPN/code pairs and 265 fitted references**. Exact public supplier records were retrieved and hashed for 52 parts, including the multipart CPU/DDR symbols. The remaining ARG02BTC3601 has no returned supplier CAD; its exact Viking manufacturer source establishes a nonpolar **0402 imperial** resistor. Its actual native lands were checked against the physical terminal dimensions, without inventing an EasyEDA record or substituting a part. [Source provenance](supplier/README.md).

## Fixed import definitions

1. **CM4 header numbering:** the exact DF40C-100DP-0.4V(51)/C531031 library uses perimeter numbering; this project's CM4 logical contacts alternate odd/even across rows. A rotation cannot reconcile these schemes. [The explicit adapter](header-import-adapter.csv) maps all 200 electrical contact positions to the original official-CM4IO-checked native locations within 0.0002 mm. The four corner fittings per header remain mechanical, without electrical nets. [Import policy](import-policy.json) retains the existing registered native geometry and forbids blind net/footprint replacement. Hirose's drawing does not number the electrical contacts; its triangular note callouts are not pin numbers.
2. **Placement references:** [supplier-reference-CPL.csv](rotation/supplier-reference-CPL.csv) prepares seven evidenced TOP angle corrections. All 265 centers/sides and every BOTTOM angle are unchanged. The full numbered-pad comparisons establish the selected EasyEDA reference, including the definite 180° CPU_WARM difference. The candidate is clearly separate from the preserved raw-native production CPL; no unknown machine convention is silently assumed. [Seven corrections and coordinate conventions](rotation/README.md).
3. **Land differences:** supplier land geometry is not a manufacturer limit. G04 and DMN native lands reproduce their manufacturer examples. PG1 has the retained 2.7 mm row span versus TI's 2.6 mm example, with bounded centered terminal capture. PMIC copper is 3.6 × 4.05 mm beneath a nominal 4.05 mm square exposed pad: 88.9% of nominal metal area, rather than the misleading comparison to the supplier's larger 4.4 mm land. Its connected ground and thermal qualification retain separate scopes. [Primary arbitration](primary-land-arbitration.json) and [all-part geometry evidence](geometry/README.md).

The missing supplier resistor record and unspecified crystal lid dot are documented exceptions, not automatic PCB redesign requirements. Keep the existing numbered crystal/reference witness; do not invent a marking.

## Verification and remaining release step

The root integration replay executed the cached identity audit, all-reference geometry comparison, full numbered rotation/adapter checks, 11 negative controls and primary-land arbitration. The real production packaging entry point was rerun and read back all 15 production members, all 265 BOM/CPL references, the existing 19-check real-export evidence, the four-lane quick-SI binding and MS108 compressed/raw image hashes. No copper or signal geometry changed, so this audit did not start another EM solve or claim a new physical simulation result.

**Before accepting a complete assembled order, reconcile the seven candidate rotations and custom header reference against the actual assembler placement preview.** Public EasyEDA records establish library geometry, not the assembler's feeder/model zero. Match the actual quantity/attrition and exact-part availability at normal checkout; cached stock is not reserved. The quote workflow was stopped by user instruction and was not restarted to perform this audit. No new quote, upload, vendor contact, terms acceptance, order or payment occurred.

Fabrication-file readiness is separate from measured function. First hardware still requires protected power/contact/thermal, mounted PCLK/TMDS, DDR and boot qualification. These are not claimed as completed or as pre-existing physical measurements.

## Replay

From the repository root, with Python and NumPy installed:

```sh
python handoff/hdmi-55x40/prototype-order/evidence/import-audit/verify-audit.py --native /path/to/exact-4f-native.json.gz
python handoff/hdmi-55x40/prototype-order/verify-order.py
```

The exact native is reproducible using the already preserved recovery and paste-only producer; this audit does not add a second layout baseline. The public CAD cache is small, immutable and attributed to **JLCEDA/EasyEDA Official Library** where indicated by its records: [JLCEDA](https://lceda.cn/) and [EasyEDA](https://easyeda.com/). Raw copyright/source fields are retained. [Result](result.json) records the finite audit and separate assembly hold.
