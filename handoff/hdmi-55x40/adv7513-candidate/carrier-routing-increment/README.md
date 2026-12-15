# Incomplete carrier relocation and routing checkpoint

Native `ac9a3c9b7e62206bc005f50ed96f02a3948126274e5dc932b33666a7c1c284e0` is a separately reconstructible engineering trial, not an accepted replacement board.

TCA9517DR moved from top (23.6, -11) to bottom (18.5, -16.5). The eight pads, ports, paste and CAD placement were mirrored against the existing pin map. An independent check verifies every pin and preserves 1550 original CPU/DRAM/connector/DDR/mechanical and fixed ADV/AVC pad objects. The eighteen-record DDR ledger passes. Its conservative package/land envelope has no reported retained-footprint overlap; the full body gate remains open.

All eight new 0.09 mm routes connect to actual existing same-net bottom copper. Independent postchecks pass 0.1 mm foreign copper and 0.2 mm foreign drill clearance. No drills were added. The old SCL0_OUT endpoint via was removed only after actual connectivity proved that its entire terminal-free group contained exactly its six annuli. Global connectivity has no group-count regression against the cleaned foundation. This does not mean those still-fragmented rails are fully connected or functional.

The TPS2553 limiter, input capacitor and ILIM resistor were translated away from twenty protected DDR spacing witnesses to centers (13.8,-10.7), (13.8,-13.3), and (16.8,-10.7). This removed the DDR conflict, but actual checks found five NEW bottom short pairs against retained power pours/vias. They are retained in unresolved-regressions.json. The candidate is NOT promoted; the limiter placement and refill require repair.

Whole-copper results are 230 metal nets, 72 disconnected nets and 107 short contacts, versus 72/117 in the cleaned foundation. The expanded new/moved-pad screen finds 357 foreign spacing findings and zero internal new-pad findings. The production export entrypoint independently rejects actual native DFM with 606 findings (the same production checker found 655 on the foundation). These checker counts have different rules and are not interchangeable. No artwork archive was generated.

Source-only power binding, current schema and the eight-route postcheck pass. These do not close connectivity, DRC, DC, thermal, interlock, isolation, HDMI or mounted timing gates. The obsolete precision carrier buck is still present in this historical trial and is separately being superseded by the dedicated carrier LDO architecture. No routes were added to that obsolete buck cohort.

The independently reviewed manufacturing fields were applied only to eFuse and limiter: 20 mask margins and 18 polygon paste records, with exact copper/source preservation and translation of the reviewed limiter windows. The superseded buck was excluded. A reviewed step stencil or separately qualified factory process is required.

Rejected trials retain compact deltas, pin-routing outcomes and actual failure receipts. Early top placements could not escape; the first eight-route attempt had two crossing traces caught by the independent checker. The final planner uses the actual surface layer for subsequent-route obstacles. No failed trial was silently accepted.

Reconstruct the committed final compact delta directly against original 957df71c with compact-circuit-delta.py. To rebuild the routing increment from source: move-limiter-cohort.py on the source-corrected145830 foundation; route-carrier-i2c.py with --bottom-right --center 18.5 -16.5 --refill-all-surface-pours; run-native-connectivity.py; retire-carrier-endpoint-via.py with that exact report; apply-aux-manufacturing.py with reviewed coupon83888a66; then the schema, route, placement, source binding, connectivity and actual-export checks. Tool hashes are recorded. The routing contract requires >2 GB free, one thread, no new drills, at most 250000 expanded grid nodes per pin and a 240-second run guard.

Manufacturing HOLD remains. The exact original MS7210 board remains unchanged.
