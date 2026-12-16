# Official connector reference follow-up

**Finite result:** the [official Raspberry Pi CM4IO design archive](https://pip.raspberrypi.com/categories/1210-design-files) supplies a numbered carrier footprint that independently agrees with the current board's intended two-header numbering direction and spacing. This closes the absence of an official *carrier-design numbered-array reference*. It does not establish a Hirose plug's physical pin1 mark, assembler zero angle, full net-role equivalence or fit to a particular carrier.

Archive SHA-256: `5ea867e17968cb9c117fbce7a982ea395d66a6ee605253a9a0879483bbfcb0aa`; member `CM4IO.pretty/Raspberry-Pi-4-Compute-Module.kicad_mod` SHA-256: `6ffd8121b216859594e847692611250e2ed0441936fd9a5e81c949ffaccf412f`. Download receipts retain the public URLs and actual byte hashes. Raw archive, vendor PDF and page images are not republished in this package.

The official footprint is a carrier F.Cu footprint with KiCad X right/Y down. Its board-centered rigid rotation into the native TOP frame is `Xnative = −Ykicad−24`, `Ynative = −Xkicad+16.5`. This transform matches all four mounting-hole centers and both header centers, including their 33.92 mm separation. With native J1 local1–100 compared to official1–100, and native J2 local1–100 to official101–200, all 200 longitudinal numbered locations agree. The official receptacle and native plug lands differ by 0.185 mm transversely because these are different land patterns; the review does not call their pad centers identical or substitute one pattern for the other.

| Witness | Official carrier after transform | Current native plug |
|---|---|---|
| J1 / official1 | (+7.30,+18.50) | (+7.30,+18.315) |
| J1 / official100 | (−12.30,+15.42) | (−12.30,+15.605) |
| J2 / official101 | (+7.30,−15.42) | (+7.30,−15.605) |
| J2 / official200 | (−12.30,−18.50) | (−12.30,−18.315) |

The existing underside drawing correctly puts native J1/J2 local pin1 on the left after the explicit X reflection used to view the module underside. The official carrier evidence supports the intended array orientation; it is not a manufacturer-TOP/CPL-zero conversion. The actual selected carrier footprint/connector suffix and physical incoming plug's mark still need acceptance against this numbered witness.

## Manufacturer mating and assembly qualification scope

The [official Hirose DF40 Series Guideline ETAD-H1015-00](https://www.hirose.com/en/product/p/CL0684-4032-1-51/documents?path=/api/v1/products/CL0684-4032-1-51/documents/items/d1ccae32-2a9b-4d33-9d59-030297045519/content?lang%3DEN), retrieved PDF SHA-256 `132d2b1a3f976284f3308bf8ccfec4e520c28bc49f44434ba55dcda564adbb2b`, has three material qualification notes. Pages5–7 were visually inspected:

- **p5 §1.1.4:** Hirose advises against using multiple rigid-board connector pairs because the pictured registration tolerances are exceptionally tight (X±0 and Y±0.01 mm), and recommends dividing one board side when multiple pairs are used. This is series-level manufacturer guidance, not a finding that the existing dual-header CM4-style arrangement is unbuildable. The official CM4IO footprint itself uses two sets. Its existence does not override Hirose's qualification concern or prove this board's placement yield.
- **p6 §1.1.7:** the specified 0.02 mm warpage scope is the **connector in its longitudinal direction**. It is not a 0.02 mm whole-PCB flatness specification. The text also calls for mounting/support precision and avoiding support solely by the connectors.
- **p7 §1.1.8:** for the listed 1.5 mm mating family, nominal stacking height is 1.5±0.15 mm; where an external structure fixes the boards, the stated operating board-spacing range is 1.5–1.75 mm. The document distinguishes that operating range from stacking-height tolerance and excludes solder thickness. Do not combine these numbers into a guaranteed assembled clearance or apply the range without the actual chosen receptacle/support arrangement.

**Concrete remaining acceptance:** the assembler/carrier team must qualify paired-connector registration, placement fixture/process, connector coplanarity/longitudinal warp, the chosen carrier/support tolerance and occupied-height stack, and actual two-header dry-fit/full engagement. Record physical pin1/numbering and machine-library orientation against these witnesses. This calls for qualification, not an automatic PCB redesign; no geometry, angle, mate option or factory acceptance was changed.

Replay: `python check-numbering.py --native <exact4f.json.gz> --output <review-dir>` downloads the exact publicly linked archive, verifies its pinned digest, and reproduces `numbering-review.json` and all200 rows in `numbered-contact-comparison.csv`. No CAD export, login, upload, vendor contact or hardware test was performed.
