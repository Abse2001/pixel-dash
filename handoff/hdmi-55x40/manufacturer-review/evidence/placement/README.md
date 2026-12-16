# Exact4f placement and mating review

**Result:** the indexed BOM and raw native-angle CPL consistently describe **265 populated parts: 117 TOP and 148 BOTTOM**. All 265 exact MPNs, native centers, sides and raw rotation values agree; all 265 pin1 source ports bind to an actual SMT land. The native contains 276 component records, not 276 assembly placements: the assembly excludes two DNP sites and nine TP records. Four of those TP records are landless virtual routing anchors, not physical probe contacts. See `excluded-native-records.csv` for the actual per-record land/aperture counts.

This read-only package is bound to native SHA-256 `4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6` and the five exact files in the existing order-packet index. No native, BOM, CPL or Gerber was changed, and no new factory CPL was generated.

## Review files

- `placement-review.csv`: all 265 populated references, exact MPN/code, current side/center/raw angle and actual pin1 source-port/PCB-port/pad witness.
- `critical-pin1-review.csv`: the 28 IC/BGA/diode/transistor/crystal/connector references, with a review-scope field separating native identity from primary manufacturer orientation evidence.
- `top-assembly-witness.svg` and `bottom-assembly-witness.svg`: editable vector board views from actual native copper-land coordinates. Hover lands/reference labels for IDs and MPNs. Labels are dense at whole-board scale; zoom or use the CSV. Red rings identify native pin1/A1. These are inspection drawings, not body/courtyard drawings, photographs or factory placement approvals.
- `critical-native-pin1-atlas.svg`: larger part-side pad witnesses for all 28 critical references, including bottom-side X reflection. Panel scales differ. The coordinates printed under each panel remain in the global board-TOP frame.
- `reused-primary/`: existing, same-native manufacturer ordinal and BGA TOP/A1 inspection vectors and provenance; no primary PDF bytes are republished. These show the primary-drawing evidence already available for seven references, with remaining limitations preserved.
- `review-summary.json` and `manifest.json`: finite checks, current input identity and deliverable digests.

## Coordinate and rotation convention

Native origin is the board center; the 55×40 mm outline spans X=−27.5…+27.5 and Y=−20…+20 mm. In the global TOP frame, X increases right and Y increases up. The raw export writes `pcb_component.center.x`, `.center.y`, `.layer` and `.rotation` directly (see `source/pipeline/module/export-native-assembly.py` in the frozen repository). It performs **no origin translation, bottom mirror or machine/library-zero correction**. Negative coordinates are intentional native coordinates; factory acceptance of that origin is still required.

The CSV retains the actual native metadata angle. Manufacturer-equivalent angles in the reused proposal are CCW relative to the particular reviewed manufacturer TOP drawing, not known assembler angles. A bottom **viewing** transform is X→−X about the board center, Y unchanged. The underside witness uses that explicit reflection; it does not prescribe a factory bottom-side CPL transform. Pin1 location metadata alone is not a primary package-mark proof.

Existing manufacturer comparison establishes U_HDMI raw R180 versus primary TOP R270 (90° reference offset), U_EXTRST raw R90 versus primary TOP R270 (180° offset), and Q_CARRIER_DISCHARGE raw/functional TOP R90. These offsets identify different drawing references; **do not add them to the CPL without the assembler's actual library/feeder convention**. J1/J2 raw BOTTOM R0 have native numbered pad witnesses, but the reviewed Hirose drawing does not establish the numbered electrical contact map or factory zero. The other 21 critical references have native pin1 witnesses here; this packet does not newly qualify their physical package marks/polarity against a primary drawing.

## Concrete BGA and carrier witnesses

| Ref | Actual copper / pitch | Native TOP A1 | Evidence scope |
|---|---|---|---|
| U1 | 324 circular lands Ø0.3599942 mm / 0.8 mm | (−1.400088,+4.950088), NW | Existing ZCZ324 primary TOP/420-ball audit reused; no library zero acceptance |
| U_DDR | 96 circular lands Ø0.3940048 mm / 0.8 mm | (−13.800012,+1.349892), NE | Exact VRP TwinDie primary TOP audit reused; no library zero acceptance |
| J1 | BOTTOM raw R0 | pin1=(+7.300000,+18.315000) | Left in reflected underside view; electrical numbering/mate remains to confirm |
| J2 | BOTTOM raw R0 | pin1=(+7.300000,−15.605000) | Left in reflected underside view; electrical numbering/mate remains to confirm |

BGA diameters are actual copper, not mask, paste or drills. All 148 populated underside height rows match current exact MPNs and centers. The largest nonconnector package bound is 0.90 mm. With the specifically considered 1.5 mm nominal mated option, **1.5−0.9=0.60 mm nominal budget** remains before opposing carrier occupancy, connector/support tolerances, solder seating, coplanarity, warp and allowance. J1/J2 standalone plug max 1.29 mm is not a substitute for the mated stack specification. No guaranteed mating or measured solder-height result is claimed; the 3 mm option/cutouts are not adopted.

**Official carrier-reference follow-up:** [connector-numbering/README.md](connector-numbering/README.md) now supplies an independently checked official Raspberry Pi CM4IO numbered-array reference: all 200 longitudinal index positions, both connector centers and all four mounting-hole centers agree after a documented rigid coordinate transform. It also records specific Hirose guidance on paired registration, connector longitudinal warpage and externally fixed board spacing. Physical Hirose plug marks, factory library zero and the actual selected carrier/support/assembly remain unqualified.

## Finite assembler acceptance record still needed

These are precise acceptance items for the eventual assembler/carrier review, not evidence of contact or an order:

1. Record the accepted units, board origin/translation, rotation sign, TOP/BOTTOM interpretation and bottom-side transform for the supplied raw CPL. Bind the resulting machine job to these exact BOM/CPL/Gerber hashes and approve first-article/placement-preview pin1 marks against the witness. No universal library-zero assumption is supplied.
2. For U_HDMI and U_EXTRST, explicitly reconcile the 90°/180° manufacturer-reference offsets with the machine library. For U1/U_DDR, match the A1 corners, exact package and primary TOP atlases. Correlate actual incoming marks/polarity and feeder/library orientation for every remaining critical reference; native source hints alone do not approve them.
3. Confirm J1/J2's physical numbered contacts and exact selected receptacle/carrier orientation against the newly available official CM4IO numbered-array witness. Qualify simultaneous registration/fixture process, connector coplanarity and longitudinal warp of both plugs; retain the actual carrier occupied-height map and worst-case stack/warp/support tolerance calculation, then physical dry-fit/full-engagement evidence. A nominal 0.60 mm budget does not close that item. The connector addendum records Hirose's series-level paired-connector advice precisely; no automatic redesign or universal mating prohibition is inferred.

Factory library zero, incoming physical marking, placement acceptance, carrier mating and manufacturing approval remain unverified. Process/stencil and exact sourcing decisions are handled by the other independent workstreams.

## Replay and verification

```sh
python build-review.py --repo /workspace/hdmi-baseline \
  --native /workspace/hdmi-ms-connector-paste-v1/candidate.circuit.json.gz \
  --output /workspace/hdmi-factory-prep/placement
```

The replay hash-checks all five indexed existing fabrication/assembly assets, independently checks all current BOM/CPL/native rows and pin1 lands, binds all 148 underside height rows, measures 420 BGA land diameters/lattice, and rejects four copied-CPL errors (reference, X, side, rotation). The three generated SVGs were XML-validated; PNG previews were rendered with Inkscape and the critical atlas was visually inspected. No build, simulation, CAM regeneration or physical test was performed for this placement packet.
