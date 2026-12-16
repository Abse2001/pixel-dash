# Populated BOM supplier identity snapshot

All **53 unique LCSC codes**, covering **265 populated references**, match the declared manufacturer part numbers in the current exact-catalogue-overlay BOM. The check accepts only case and whitespace formatting differences; it does not remove order-code suffixes, change packages or treat other manufacturers' parts as aliases. No BOM, source component, footprint, copper, image or supplier selection was changed.

`summary.json` pins the actual BOM SHA256 `fde5bc230da9ff4c07848cad46c8a2231bfc7b4e3b187a34322d77c840529c33`, every reference/code/expected-MPN pair and each retained public Product schema. The source BOM is [the real same-native assembly-overlay replay](../ms7210-minimal-clearance/exact-sourcing/assembly-overlay-replay/replay-receipt.json), bound to native4f. The original full fabrication export remains archived independently.

51 public pages were freshly read; the two already verified corrected TI/Diodes records reuse their explicitly dated prior snapshots. Each record distinguishes its evidence origin and observation time. Complete public HTML is not retained; its hash is recorded, while the extracted Product schema is retained. No signed-in account, order, reservation or vendor message was used.

Verify the retained inputs from this directory with `sha256sum -c SHA256SUMS`. To read fresh catalogue identities into a **new output directory** from a complete repository root:

```sh
python3 handoff/hdmi-55x40/ms-populated-supplier-identity/check-public-catalogue.py \
  --bom handoff/hdmi-55x40/ms7210-minimal-clearance/exact-sourcing/assembly-overlay-replay/bom.csv \
  --prior-evidence handoff/hdmi-55x40/ms7210-minimal-clearance/exact-sourcing \
  --output /absolute/new-public-catalogue-review
```

The reader uses three bounded public requests at a time, preserves errors and never rewrites a BOM. Future snapshots may differ. Catalogue identity is not proof of authenticity, package/pin compatibility, current inventory, delivery, consignment, placement orientation or factory acceptance. Public offer/stock fields are incidental captured data and are not availability guarantees. All factory acceptance and manufacturing approval flags remain false.

The [independent offline peer](recovery-peer.json) verifies literal MPN equality for all53schemas, all265native/BOM references, native supplier codes or the exact two-entry sourcing overlay, every evidence hash and all55input checksums. It uses no normalization and rejects wrong SKU, wrong MPN and case-only MPN mutations. This supplements the bounded reader result without repeating network requests or widening availability/factory claims.
## Nominal passive metadata cross-check

`native-passive-nominals.json` compares all **233 typed native resistance, capacitance and inductance values** against the retained catalogue properties for the selected exact MPNs. All match. The reader pins the same native and actual overlay BOM hashes; SI-prefix conversion is numeric formatting, not an electrical tolerance waiver.

Two custom source records have no typed nominal field: `C_CARRIER_HOLD` selects a catalogue 22 µF part and `R_CARRIER_DUMP` a catalogue 1 Ω part. They are listed explicitly rather than counted as typed comparisons. This audit does not establish biased/hot capacitance, pulse/current capability, tolerance, startup or thermal performance. Reproduce from a complete checkout with the current native restored as documented in the [review kit](../ms-current-review-kit/README.md):

```sh
python3 handoff/hdmi-55x40/ms-populated-supplier-identity/check-passive-nominals.py \
  --native /absolute/restored-current/candidate.circuit.json.gz \
  --bom handoff/hdmi-55x40/ms7210-minimal-clearance/exact-sourcing/assembly-overlay-replay/bom.csv
```
