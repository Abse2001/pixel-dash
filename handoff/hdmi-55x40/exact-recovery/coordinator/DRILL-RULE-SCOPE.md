# Drill-clearance rule scope

Manufacturing HOLD. The historical handoff's line 434 describes its 0.200 mm screen as traces, inner-layer pours and inner-layer via lands; it does not describe every outer-layer pad/pour. Preserve that scope when reproducing its zero-finding result.

The current [JLCPCB rigid capabilities](https://jlcpcb.com/capabilities/pcb-capabilities), read 2026-12-15, separates these categories:

- Inner-layer via-hole clearance to copper: 0.200 mm.
- Via-hole clearance to tracks: 0.200 mm.
- Multilayer 1 oz track width/spacing: 0.090 mm.
- Pad-to-track spacing: 0.100 mm, locally 0.090 mm for BGA.
- Different-net SMD-pad spacing: 0.150 mm.

The retrieved table does not explicitly assign the inner-layer drill-to-copper value to every outer-layer pour. A universal 0.200 mm all-copper diagnostic therefore has broader scope than the archived screen; its extra findings must remain visible and separately classified rather than being called the same test or silently discarded. This is a rule-scope observation, not supplier acceptance or a waiver.

The strict audit's minimum is exact via m_via_717 to bottom GPIO_IO pour m_pour_3265: drill-wall gap 0.1518851498 mm. With the actual 0.150 mm hole and 0.250 mm annulus diameter, the corresponding concentric via-land-to-pour gap is0.1018851498 mm. This arithmetic does not resolve every applicable outer-layer process requirement. Keep the exact native bytes unchanged, retain categorized witnesses, and require documented applicable rules and finished-artwork checks before a fabrication decision. No supplier was contacted.
