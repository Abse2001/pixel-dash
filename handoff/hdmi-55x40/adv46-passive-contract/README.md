# Held62 remaining 46 passive source/land contract

This is a source and footprint preparation checkpoint. It places **zero**
components and does not change native copper. Manufacturing remains on hold.

`contract.json` binds 27 resistors and 19 capacitors to the exact held62 native
SHA `e5fd693bcc4eb25474ea7d4dbd9e39af6e8c3f913732e18fb2d83b7d62ab25ce`.
The three RC-path owners `L_ADV_3`, `C_ADV_3`, and `C_ADV_PIN29` remain with the
separate power workstream. The already placed REXT owner is also excluded.

The 26 guarded source-only operations add reviewed exact resistor MPNs. All
existing source ports, values, net keys, and every other native record are
preserved. These operations have not been applied to the live native candidate.
The coordinate-free land templates use the previously reviewed Vishay 0402 and
Samsung metric1005 patterns in `adv-passive-proposal`. No obsolete power-net
partition is restored from that older catalogue.

There are 50 actual physical pin anchors. In particular, the nine ADV supply
bypasses identify their individual numbered package pins, including pin51,
even when they share a source-net key. The ten translator bypasses identify
the actual B/D/H/L/N power balls on their proper VCCA/VCCB side. Signal pull-downs
anchor at the receiver; the PCLK series termination anchors at the translator
output. The existing OE pull-up anchors describe held62 only: the separate
buffered-OE derivative must explicitly rebind its intended input node.

`verify.py` independently checks the source operations, exact pin identities,
pin/pad hashes, land gap and dimensions. It rejects six deliberate errors:
wrong same-net pin51 anchor, swapped translator supply anchor, wrong metric
lands, wrong bottom transform, source-port net mutation, and changed resistor
value. The transient 3,506-record source derivative passes both actual pinned
schema implementations with all fields retained. These checks establish source
and template consistency; they are not routing, DRC, export, simulation, or
electrical qualification.

The subsequent read-only placement screen retains all actual held62 copper,
drills, and fixed component bodies. `search-poses-coarse-v1.py` is the exact
hash-pinned producer of `pose-opportunities.json`: 268,272 poses on a .2mm
grid. The parameterized `search-poses.py` adds .05mm fine-grid searches for
pins11,12,25 (264,600 additional poses). Every prospective land is excluded
from all 438 protected regions, clears all bores by .2mm, and clears other
component assembly lands by .15mm even on the same net. Same-net land sharing
is not an implicit assembly exception. Plane-rework candidates are recorded
separately and have not been cut.

The fine screen finds 12 clear pin25 candidates (nearest bottom centre
21.55,-14.4, rotation90); it finds no clear pin11/pin12 candidate within this
bounded 2.6mm neighbourhood. Pin12 has 166 candidates requiring plane rework.
The current TOP REXT and all other held62 geometry remain fixed in these
screens. This is not a proof that the board cannot fit these capacitors.

`joint-pack.py` checks the recorded nearest candidates against each other.
It correctly finds **no complete joint placement**: two bypasses lack clear
individual sites, and four candidate-pair conflicts remain. These concern
pin1 versus pulldown18, pin51 versus pulldowns5/6, and pulldown5 versus6.
Pulldowns may be placed elsewhere on their actual signal nets; a useful next
screen is near the translator outputs instead of the receiver pins. The
script's search is limited to up to24 recorded nearest poses per owner, so
its no-fit result must not be generalized to the board. No candidate has
been placed in the native file, and no final-board simulation has been run.

`search-pulldowns.py` adds a separately recorded 110,808-pose screen for the
19 non-clock pulldowns at their actual translator-side signal endpoints.
Each alternate endpoint is resolved from the exact source-net key to one
actual translator source port and PCB port; their complete record hashes
are included. Source connectivity is unchanged. This removes all four
unavoidable candidate-pair conflicts in the nearest-pose lists. The bounded
40-second combined packing attempt records 13 mutually compatible candidate
parts before its limit, **not** a complete placement. Pin11/pin12 still lack
individual clear sites. A larger or more spatially diverse candidate set and
the independently reviewed REXT relocation remain useful next steps.

Reproduce with the pinned Python environment:

```sh
python build-contract.py "$NATIVE62_GZ" "$PASSIVE_CATALOGUE" contract.json
python verify.py "$NATIVE62_GZ" contract.json /tmp/hdmi-adv46-source.json verification.json
bun ../primary-power-source-contract/check-schema.mjs /tmp/hdmi-adv46-source.json \
  "$TOP_SCHEMA" "$NESTED_SCHEMA" > source-schema.json
python search-poses-coarse-v1.py "$NATIVE62_GZ" contract.json "$PRIMARY95_DIR" \
  "$PIPELINE_MODULE" pose-opportunities.json
python search-poses.py "$NATIVE62_GZ" contract.json "$PRIMARY95_DIR" \
  "$PIPELINE_MODULE" pin25-fine-opportunities.json --only C_ADV_PIN25 --step .05
python search-poses.py "$NATIVE62_GZ" contract.json "$PRIMARY95_DIR" \
  "$PIPELINE_MODULE" pin11-12-fine-opportunities.json --only C_ADV_PIN11,C_ADV_PIN12 --step .05
python joint-pack.py contract.json pose-opportunities.json joint-pack-result.json \
  --extra pin25-fine-opportunities.json --extra pin11-12-fine-opportunities.json
python search-pulldowns.py "$NATIVE62_GZ" contract.json "$PRIMARY95_DIR" \
  "$PIPELINE_MODULE" translator-pulldown-opportunities.json
python joint-pack.py contract.json pose-opportunities.json translator-joint-pack-result.json \
  --extra pin25-fine-opportunities.json --extra pin11-12-fine-opportunities.json \
  --extra translator-pulldown-opportunities.json
```

All five input hashes/schema identities are recorded in the output receipts.
The native and catalogue inputs come from the exact62 artifact and
`adv-passive-proposal/passive-catalog.proposed.json`, respectively. This packet
has no footprint coordinates, solder-mask/stencil approval, connectivity claim,
application power rating, or current-board SI claim. Next work is legal joint
placement, explicit routes/returns, manufacturer mask/paste overlay, and the
same-revision native/export/CAM/electrical regression.
