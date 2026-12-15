Read-only control placement opportunities on rejected PMIC v17

This packet searches the immutable v17 native SHA256 `3affd4be60dfaaf688ce864dfecb53839efc0b195a40b239ec826f3ed772ee73`. It edits no native/source record and does not promote v17. That trial has unresolved copper, connectivity, body and production-export failures. The later v18 is a different native and must be checked separately.

`top-search.py` retains the initial TOP-only trial: eight small components found, neither six-pin IC fit with retained drills and the chosen search area. It omitted C_CM4_PG3 and is not a complete proposal. `uncoupled-search.py` expands to both sides and the whole board, retaining an explicitly rejected proposal whose capacitors were too far from their ICs. These are diagnostic bounded-grid results, not proofs that a TOP placement cannot exist after rerouting.

The intermediate `native-envelope-search.py/result.json` used only native body records and found the eleven poses first instantiated by SI in v19. Those records underestimated the DBV6 body in one axis and do not qualify that trial. Its independent audit and exact JSON are preserved with the `native-envelope` names so the historical SHA remains reproducible.

The final `search.py` considers four rotations on a 0.2mm grid, fixes each earlier chosen part, and keeps VIN/CT capacitors on their owner's side, ranked by the actual transformed owner pin. It replaces the two moving DBV6 bodies with conservative flash-inclusive2.25×3.55mm envelopes (bare1.75×3.05 plus0.25mm per side); the other native body envelopes remain unqualified. It reserves both separately proposed power fragments (`0e2e3d5...` LT3041 and `aef1918...` LT3045), including their lands and bodies, plus the two TOP output-capacitor bodies. A future power-fragment change invalidates these reservations. The final result packs all eleven requested control parts and thirty pads. U_LS is BOTTOM10,5.4, rotation0; its VIN/CT capacitors are BOTTOM7.4,4.6 and12.4,6.4, rotation90. U_CM4_PG3 is BOTTOM19.8,16.2, rotation0, with CT atBOTTOM21.8,14.2, rotation0. See `result.json` for all explicit poses and reservation digests. The PG CT is still about3mm from the target pin; electrical routing suitability is not established.

The independent `audit-selected.py` performs brute-force checks against retained same-side fixed pads and native body envelopes, all drills, projected DDR copper/via lands, board edges and mounting bores, using the same explicit two DBV6 primary overrides. It also checks all selected parts against each other and the exact two reserved fragments. Its scoped result passes for eleven parts/thirty pads. Three controls reject a fixed-PMIC collision, missing selected part and incorrect native binding. The extra screw-head exclusion is an engineering4.5mm head plus0.2mm radial assembly target, not a manufacturer requirement. Other source body records are only coarse envelopes; a manufacturer-based whole-body check remains separate.

No non-DDR trace, via-land or pour clearance, capacitor loop, active source sequence, control routing, underside height or thermal pass is claimed. In particular, BOTTOM TPS22918/TPS3808 DBV heights must be checked against actual minimum mated clearance/warpage. Nominal1.5mm is not a height qualification. These coordinates are opportunities for the native owner to instantiate and fully check, not assembly instructions or fabrication readiness. Manufacturing HOLD remains.

```sh
python search.py /path/to/v17/native-floorplan.circuit.json.gz result.json \
  --reserve ../carrier-ldo-closeout-candidate/replacement-power.fragment.json \
  --reserve ../adv-pg-reference-review/ldo-trial.circuit.json
python audit-selected.py /path/to/v17/native-floorplan.circuit.json.gz result.json audit.json \
  --reserve ../carrier-ldo-closeout-candidate/replacement-power.fragment.json \
  --reserve ../adv-pg-reference-review/ldo-trial.circuit.json
```

The final search/audit require the primary package-facts file at the default relative path `../package-body-facts/reviewed-package-facts.json`, SHA256 `e3f800d3a55c4b27930d988bc27126ef08a99edb971efe037639e8669096b765` from independent power checkpoint `7fbc49f47f0530be231877f1e4d5a5044042e4a2`. `--body-facts` can locate those exact bytes elsewhere. The pre-binding final poses from root checkpoint `f90ff42` have identical coordinates and remain the provenance for SI v23; this follow-up adds only source-proof/script bindings.

Python requires Shapely. The native is reconstructible from SI's separate v17 delta; it is not duplicated here.
