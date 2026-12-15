# Incomplete control-cohort placement trials — no promotion

These are actual native variants following the PMIC relocation, not completed boards. The original recovered design remains unchanged. All compact deltas restore against original SHA957df71c...fbd8. No artwork was produced; every actual production export failed at DFM as intended by the safety gate.

| Native | Basis | Disconnected nets | Contacts | Production DFM |
| --- | --- | ---: | ---: | ---: |
| v18 | earlier PMIC repair | 86 | 144 | 759 |
| v19 7ce7c2fd... | eleven native-envelope poses | 92 | 148 | 704 |
| v20 7dda4d1b... | one actual VIN reconnect | 92 | 148 | 704 |
| v23 b177c5df... | eleven primary DBV-body poses | 92 | 167 | 866 |
| v26 8b769a29... | explicit 30-pad surface-plane clearance | 92 | 162 | 857 |

v19 uses exact proposal 74e501e9... frozen as native-envelope-poses.json. The actual native-envelope geometry audit passes, but the independent primary DBV body audit FAILS five pairs: U_LS versus reserved LT3041 input F, its input/CT capacitors, and PG3 versus its capacitor/GPIO3 pullup. This contrasting evidence is preserved; a smaller incorrect body is never used to claim physical fit. A later changed proposal was rejected by the actual native pose-identity assertion before the correct frozen blob was supplied.

v20 adds one guarded 0.800000001 mm bottom VIN5 trace to the retained fitted C_LS_IN 10uF CL10A106KP8NNNC. The capacitor's GND escape is blocked and remains explicitly unrouted. Actual VIN groups improve17→16, while the disconnected-net count remains92. All13 local carrier/cap traces pass the independent foreign-copper/drill screen. This partial connection is not full load-switch reconnection.

v23 instantiates exact primary-body proposal 2c4a162d... from root commit f90ff42, frozen as primary-body-poses.json. U_LS bottom(10,5.4), CIN(7.4,4.6), CT(12.4,6.4); PG3 bottom(19.8,16.2), capacitor(21.8,14.2), with the remaining six pullup poses in the receipt. Both DBV packages use conservative flash-inclusive canonical2.25×3.55mm bodies. Independent actual geometry passes all30pads/body/edge/every-drill/projectedDDR/explicit old power-reservation checks. This is not nonDDR trace/pour approval: real global copper fails substantially. Height1.45mm against a nominal1.5mm underside target remains unqualified for minimum mated gap, solder standoff and warpage. New power fragment revisions require fresh reservation checks.

LDO2 is repaired to(18.7,2.2); OUT2 remains(23.5,12.8). Their actual independent body, all-drill and proposed screw-head checks now pass; CPU bulk remains fixed. Native sources, vias and pours are unchanged at the move step, as are all3 switch-loop lengths. The producer preserves2304 fixed input objects including CPU/DDR/connectors and ADV/AVC lands, and the approved18-record DDR ledger. Explicitly endpoint-bound old nonDDR traces are retired for rerouting with their hashes recorded; other old copper remains visible to the real checker.

v26 only refills surface copper around the30 selected control pads with0.101mm clearance, preserving a0.5mm projected DDR guard, all154 original DDR/mechanical protected records and the frozen ledger. It reduces contacts167→162 and DFM866→857; all remaining failures stay in the packet. No global power/DC/reference/return-path qualification is inherited. Placement producer pin1-location display metadata for moved controls still requires normalization against actual transformed pin1 before eventual CPL approval; actual source-port/land coordinates are the electrical input to these checks.

Run move-pmic-controls.py with the frozen proposal and --ldo2-center 18.7 2.2, then the current-schema checker against original 957df, run-native-connectivity.py, check-control-placement.py --dbv-primary-body with exact --reserve files, audit-native-floorplan.py and the pinned run-actual-native-export.py. Receipts bind native/pose/tool hashes. Actual code source paths and the unchanged old-reservation hashes are retained; they do not imply adoption of those still-changing power proposals. All variants remain manufacturing HOLD and fullNativeElectricalPassed=false.
