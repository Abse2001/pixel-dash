# Deliberate body catalogue r4 — manufacturing HOLD

R4 catalogue c90f7895888733e97e076aa9c98cfbc228e3d8abea55cf9cbb354b810fe46640 adds only exact TNPW0402887RBEED, CL05C102JB5NNNC and SN74LVC1G17DBVR. These are explicitly authored new source orders on held v45/v41/v47. They are not aliases for generic/legacy parts. Exact source cardinality and actual land-to-body axis are checked. Manufacturer body facts, visual review and source adoption bindings are recorded in peer-review.json and actual-v47-source-binding.json. The original957df and fitted geometries are untouched.

The three body maxima are respectively1.05×.55/H.40mm,1.05×.55/H.55mm, and2.25×3.55/H1.45mm. The TI value includes allowed .25mm flash per side around bare1.75×3.05 resin. Pin1→3 unsigned Y supplies its body orientation; no CPL/pin1 assembly approval follows. Vishay's two-terminal long axis is independently bound to the actual TOP270 lands. Samsung's exact source ECO leaves both ports/eight physical rows unchanged. G17's exact actual source ECO matches reviewed root/power proposals; all other native records remain equal to v45. Functional reset, rail sequencing, loaded analog limits and physical tests remain separate.

build-catalog.py REPO OUT reproduces r4 from frozen r3 and hash-pinned reviewed contracts. Existing profiles, archived source identities, exclusions and project gap criteria are unchanged. Only38-profile provenance paths now point to preserved byte-identical old38-part facts, because the mutable power packet has advanced to41selected proposals. No old unknown aliases become known. Frozen r3/r2 report/catalogue hashes remain unchanged. Body checker geometry code c5ccba60 is unchanged; shared contract hash is7a6bfe0c. Actual runner pins all15 current source/data files plus four real JavaScript implementation files before/after execution.

| Same native | r3 unknown / findings | r4 unknown / findings | r4 axis failures |
| --- | --- | --- | --- |
| ADV v35 0a5db20f |18 /18 |18 /18 |0 |
| REXT v45 9f4cbaf9 |18 /12 |16 /12 |0 |
| G17 v47 159e3e53 |19 /11 |16 /12 |0 |
| MS fitted1.8 850e9f8c |16 /12 |16 /12 |0 |
| MS fitted3.3 5f0dbdcc |17 /12 |17 /12 |0 |

Every old witness stays equal. R4 restores the previously unscreened U_CPU_COLD/C_CPU_COLD pair when G17 becomes known; that additional v47 finding is not hidden. Latest held v49 fac367c5948ec0fc3dfefa2310c153261a3b96e4be2f9d9b7338611596c704df deliberately relocates/reconnects the CPU bypass capacitor, giving16unknown/11findings/zero axis failures. Its compact original957df delta was independently reconstructed. Packet manifests are verified; neither the rejected TOP-AVCv46 projection nor sibling power trials are adopted into v49.

Twelve actual body unit controls pass: three new exact parts; each wrong90degree axis and duplicate source pin rejected; similar unreviewed G17/REXT orders and the old Fenghua alias remain unknown. Ten actual production export rejection controls and composite/BOM controls pass. Current v47/v49 actual production export still exits1 at165source failures/55unplaced before DFM/artwork. No expensive copper solver was duplicated. SI's hash-bound v49 copper remains224nets/90opens/157contacts with17scoped routes; those failures and unknown bodies remain HOLD.

Reproduce actual units with test-body-contracts.py REPO V47_GZIP FRESH_WORK RECEIPT using the selected Python environment. Invoke the actual audit-native-all-bodies.py on a raw native with its exact expected digest for complete body reports. For oldr3 comparisons use preserved catalogue-r3.json and its original shared-contract digest or checkout the archived r3 commit. Full native/revision identities and per-run report provenance are preserved in comparison.json and compressed reports. Source/land/CPL/mask/paste, hot effective capacitance, full power/PDN, return paths, DDR, HDMI, mounted reset/startup/brownout, thermal and hardware qualification remain open. No manufacturing approval, order, publication or merge.
