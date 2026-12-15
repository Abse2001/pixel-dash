# Current release matrix

**No common revision is released. Manufacturing HOLD.** Stable archived ADV failure reference remains v11; newer trials and source proposals are preserved separately. Scoped passes cannot be combined across hashes.

| Revision or evidence | Actual result | Remaining hold |
| --- | --- | --- |
| Exact MS7210 `957df71c`, fitted `850e9f8c`/`5f0dbdcc` | Archived v1 copper/connectivity/CAM evidence passes its stated scope. Current r3 fitted-body screen has16/17 unsupported envelopes and12 conservative clearance findings each (r2:21/22 and11; r1:22/23 and12). | Full body evidence, factory sourcing/orientation and physical/electrical qualification. |
| ADV v11 `8e7deae0` | V1:72 opens,102 short contacts,591 DFM findings; no artwork. V2 controls reject56 unplaced sources. | Complete physical implementation and all subsequent gates. |
| I2C/decoupler v16 `3c7a1e27`; DGKR v29 `734c4aa3` | V1:72 opens,99 contacts,581 DFM findings;12 scoped routes pass. V29 package/source reference is independently rebound. Current actual v2 v29 stops at56 unplaced sources before DFM/artwork. | Unrounded copper/paste process, global faults, source/power changes, full common-revision checks. |
| PMIC/control v17/v18/v19/v23/v26 | Archived v1 DFM755/759/704/866/857 respectively; opens86/86/92/92/92. Retained local opportunities do not qualify full native placement or routing. | Rejected/regressing trials, unknown bodies and global reconnection. No promotion. |
| Exact-order v30 `68d425b4` | One U_EXTRST source record changes; all physical and port rows stay equal to v29. | Row-span/CPL reference remain unqualified; no new copper or board pass inherited. |
| Combined v35 `0a5db20f` | Pinned v26/v29/v30 composition preserves all foundation pours and 2,918 fixed/via objects. V1 remains 92 opens/162 contacts/857 DFM. Independently replayed current v2 stops at 168 source failures/56 unplaced; current r3 standalone body: 18 unknowns/18 conflicts (r2:23/16; frozen r1:38/five). No artwork. | Not promoted. Complete source placement, body contracts and routing on one revision. |
| PG/LT3045/LT3041 proposals | Scalar contracts, source ECO bindings and unit references are retained. Latest2.2k SW pull-up gives2.61187V in the stated reset corner. Old10k hypothesis is invalid;4.7k was superseded. | Not adopted into the native. PG placement, complete routes, dynamic/current/thermal/Ceff and measured fault behavior. Old control poses reserve specific older fragments. |
| Firmware | Canonical MS103-check image and separate ADV124-check diagnostic image are preserved. ADV has no video-enable opt-in. | No hardware boot; no proof of physical OE state, interlock, clock, DDR or HDMI performance. |
| Frozen MS evidence inventory |32 pinned artifacts match; nine required external evidence classes remain missing. | This inventory covers the MS identities, not an ADV release or a v2 fabrication pass. |

The exact processor is AM3354BZCZD80:90°C maximum junction. The85°C copper-resistivity or hypothetical LDO-ambient screens do not establish a system ambient rating. Height checks must use actual native side/placement: C_CARRIER_HOLD is TOP in v29; no underside conflict is inferred from its generic height. The old bottom TCA DR1.75mm versus nominal1.5mm issue motivated DGKR1.1mm, whose actual mating clearance is still unqualified.

Receiver limits, calibrated full-path HDMI/TMDS, mounted PCLK, source/return load distribution, hot/aged effective capacitance, thermal margins, startup/brownout and full DDR/hardware tests remain open on one common final revision. The intended SW/HW OE split is not implemented merely by compiling an optional kernel hook. The unchanged native shared10k OE cannot borrow the corrected proposal's reset margin.

The top-level `index.tsx`/published prototype is older than the recovered native. Reproduce the original using its pinned118-base+delta; use explicit staged, source-bound native manifests for current export work. No new design is published, ordered, merged or marked ready by this checkpoint. Machine identities, receipts and tool versions are in `release-matrix.json`.

Independent v35 reconstruction/export/body and four power replays are recorded in `v35-independent-review/`. The assumed 10 µH full-load release transient screen fails; no alternative topology is adopted. The reviewed `power-body-facts-v2` packet records TNPU0603 maximum length 1.70 mm, correcting the earlier 1.60 mm helper. Catalogue adoption is explicit in r2; historical candidate application metadata is not silently changed, and earlier local geometry passes do not qualify that body envelope. The retained TXU0104PWR primary body/axis review is in `../retained-txu-body-review/`; its reviewed fact is adopted in r2; archived r1 counts remain unchanged.

The deliberate body-catalogue r2 revision and current negative/entrypoint controls are in `../release-gate-v2-r2/`. Its exact profiles and source-axis validation do not qualify old invalid aliases or change native geometry.

Radius-aware tooling and independent current replays are in `../rounded-copper-integration-review/`. Native v35 remains230/92/162 under the new rendered loader and still stops at source completeness in production export. The new DGKR coupon is not adopted into any native. Five retained body facts are now deliberately adopted in r3; all frozen r2 receipts/counts remain unchanged.

The peer-reviewed retained-profile r3 comparison, new witnesses, exact source/axis controls and current15-file actual export controls are in `../release-gate-v2-r3/`. Body profile admission does not establish DDR electrical, manufacturing or hardware qualification.
