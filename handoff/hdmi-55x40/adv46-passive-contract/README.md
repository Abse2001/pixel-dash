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

Reproduce with the pinned Python environment:

```sh
python build-contract.py "$NATIVE62_GZ" "$PASSIVE_CATALOGUE" contract.json
python verify.py "$NATIVE62_GZ" contract.json /tmp/hdmi-adv46-source.json verification.json
bun ../primary-power-source-contract/check-schema.mjs /tmp/hdmi-adv46-source.json \
  "$TOP_SCHEMA" "$NESTED_SCHEMA" > source-schema.json
```

All five input hashes/schema identities are recorded in the output receipts.
The native and catalogue inputs come from the exact62 artifact and
`adv-passive-proposal/passive-catalog.proposed.json`, respectively. This packet
has no footprint coordinates, solder-mask/stencil approval, connectivity claim,
application power rating, or current-board SI claim. Next work is legal joint
placement, explicit routes/returns, manufacturer mask/paste overlay, and the
same-revision native/export/CAM/electrical regression.
