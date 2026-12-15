Independent actual TCA9517 DGK trial review

This extracts the actual placed eight-pad package from SI's separate v25 native `af69660668ab29c606663e2b066518b88aa431822fc5386820a5816ea79c0efe`. The isolated coupon is `57d8de4249f1f0a9efe47acd8cc40b60529473e99a7eef43b6af6623166e64ca`. It is a review artifact, not a full board or an adoption of v25. Later supply-route repairs produce different native hashes and require their own checks.

The original TI TCA9517 SCPS242D includes both DR/SOIC and DGKR/VSSOP orderings. The replacement intentionally uses the same TCA9517 device, not TCA9517A. Primary pin functions(page4), ordering(page18) and rendered/visually inspected DGK0008A outline/lands(pages25/26) support the new package. The independent63 checks pass: all eight source-port rows/identities are byte-equal to stable v11; the source component changes only its package MPN and removal of an unverified SOIC supplier code. The BOTTOM pin map mirrors TOP X correctly, at center19,−16.5, rotation0. Land size is1.4×0.45mm, pitch0.65mm, row centers±2.2mm. Three controls reject missing bottom mirroring, a swapped port and an unreviewed A-family substitution.

The package drawing has **different** exclusions: vertical3.1mm excludes0.15mm mold flash per side, while horizontal3.1mm excludes0.25mm interlead flash per side. The conservative canonical body is therefore3.6×3.4mm, not3.4mm square. Maximum seated height is1.1mm. The layout owner was informed and independently reran the corrected body screen. Actual carrier mating tolerance/warpage is still unqualified.

Both installed schemas retain all sixteen copper/paste records. The actual converter plus independent Gerbonara parsing reproduces all eight BOTTOM copper, explicit mask(+0.025mm per edge) and1:1 rectangular paste objects, with no TOP objects. Those are nominal geometry checks. The TI R0.05 rounded copper corners are not implemented by the rectangle source; that deviation is unapproved. Paste/process/stencil, solder, supply sequencing, full connectivity, whole-board CAM and physical mating are separate. The RAW-VCCA source ECO is not adopted by this package change: the actual source remains GPIO_IO on VCCA, preserving the baseline net contract.

Manufacturing HOLD remains. No receiver, EMI, thermal, boot or bench pass is asserted. Reproduce using SI's reconstructible v25 and archived v11, Python/Gerbonara, and the implementations in `../adv-pg-reference-review/toolchain.json`:

```sh
python review.py /path/to/v25/native-floorplan.circuit.json.gz /path/to/v11/native-floorplan.circuit.json.gz .
node ../adv-pg-reference-review/validate-coupon.mjs actual-placed-coupon.circuit.json /path/to/schema/index.mjs /path/to/nested/schema/index.mjs
node ../adv-pg-reference-review/export-coupon.mjs actual-placed-coupon.circuit.json cam /path/to/converter/dist/index.js
python check-cam.py actual-placed-coupon.circuit.json cam cam-review.json
```

`rebind-v29.py` additionally checks the exact later v29 SHA`734c4aa3f21031611d355817072e93c581fa23136a2d31c2a01cc57daba302d0`: all35 source/component/port/land/paste/CAD package records are byte-equivalent to reviewed v25. It does not carry over route or full-board qualification. The result is in `v29-rebinding.json`.
