Independent review of the separate LT3045 / quad-monitor / output-enable switch references

The exact four-IC source-only coupon from power checkpoint `cbd8a132a84d3da1b92f58142b3974fcb28613f8` has SHA256 `1db51f79ab8d04c4983863321fc5b00800b2c966ab856262c80999b69fb31766`: 49 copper lands. The separate nine-part LT3045 trial has SHA256 `aef1918c442b92d4b38fffa0fa84149671d4d8446fcf3d593d0fb463cadd8fff`: 27 lands, including the eleven LT3045 lands reviewed here. These are preserved unchanged. Neither file is the board or an adopted source ECO.

The independent reference checker uses primary pin functions and coordinates, not the producer's `locations`/function tables. Its 274 reference checks and 62 bottom-LT3045 checks pass. LT3045 pin1 is bottom-left in the horizontal TOP land frame; a 270-degree TOP rotation puts it left-top, then BOTTOM X-mirroring puts it right-top. Copying a drawing's BOTTOM view into TOP artwork would reverse electrical identities. The TMUX special 0.7mm land belongs to pin1; pin16 remains ordinary. All source/PCB port bindings and complete physical pin coverage are checked.

The ADI LT3045 RevD pages2/29, LTC2962 RevA pages2/18, TI TMUX1511 RevB pages3/37, and TI SN74LVC1G07 RevAG pages3/31 were read; package drawing pages were rendered and visually inspected. `primary-receipts.json` identifies public manufacturer PDFs by URL and digest. Their full PDFs and page images are not republished.

Four semantic negative controls reject an ordinary-sized TMUX pin1, swapped LTC pin function, unmirrored bottom LT3045, and exchanged EP dimensions. A fifth negative control runs the actual converter with a changed copper width and the independent Gerbonara parser rejects it against the original source. Both installed schemas retain all 49 reference lands and 27 trial lands. Actual converter copper matches every source rectangle on both sides, for both files. This is a coupon copper roundtrip, separate from the board's production `export.ts` gates.

Manufacturing HOLD: these copper profiles have square corners, unlike the rounded manufacturer profiles. Their rectangular land envelopes and pin maps pass this scoped check; the deviations are not approved. Component `width`/`height` metadata is not a flash-inclusive physical envelope: for example DCK0005A excludes protrusion up to0.25mm per side. The checker verifies the producer's bare-package metadata, not complete physical-body clearance. There is no explicit paste or qualified mask. The converter emitted no paste apertures and used unqualified 1:1 default mask openings. Stencil, EP windowing/vias, assembly process/CPL, complete application network, native power/logic routing and whole-board CAM remain open. No physical fit, thermal, receiver, boot or HDMI test is asserted.

Reproduce with Python/Gerbonara and the implementations in `toolchain.json`:

```sh
python check-primary.py reference.circuit.json primary-audit.json
python check-primary.py ldo-trial.circuit.json ldo-bottom-audit.json --ldo-trial
python run-controls.py
node export-coupon.mjs reference.circuit.json reference-cam /path/to/converter/dist/index.js
python check-copper.py reference.circuit.json reference-cam copper-audit.json
node export-coupon.mjs ldo-trial.circuit.json ldo-trial-cam /path/to/converter/dist/index.js
python check-copper.py ldo-trial.circuit.json ldo-trial-cam ldo-copper-audit.json
node validate-coupon.mjs reference.circuit.json /path/to/schema/index.mjs /path/to/nested/schema/index.mjs
```
