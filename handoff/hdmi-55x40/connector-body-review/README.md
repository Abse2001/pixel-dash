Primary header envelope correction and a pull-up move opportunity

The downloaded, visually inspected Hirose primary drawing EDC3-311351-00 rev10 identifies the exact DF40C-100DP-0.4V(51) table row. Its maximum length is21.72mm. The resin width maximum is2.05mm; overall lead/occupied width maximum is3.17mm. Maximum height is1.29mm. The 3.17mm overall width must not be labeled resin body. `primary-facts.json` records dimensions, tolerances, URL and file digest; the manufacturer PDF/image is not republished.

For original/fitted J2 at−2.5,−16.96, a source-bound independent screen compares R_HDMI_SCL_PU at−13.5,−18.55 against both header envelopes. Using the old1.05×0.55mm resistor body, the resin-envelope gap is0.040mm, below the0.1mm project criterion. A larger1.10×0.60mm engineering sensitivity bound reduces it to0.015mm. Overlap with the complete occupied bounding rectangle is conservative; it does not prove actual metal/body collision. The old body table's21.6×3.4mm header envelope did not faithfully separate these primary dimensions.

An explicitly unadopted resistor center−13.9,−18.55 clears both header envelopes by at least0.240mm under both resistor sensitivity bounds. The exact resistor primary body remains unverified. This proposal still needs actual copper/drill/route/all-neighbor checks. It does not move the protected connector or change the recovered original. SI owns any separately named native trial.

The drawing also calls out120µm stencil and80% lead opening ratio; this packet does not generate or approve those manufacturing apertures. Actual mating geometry, placement tolerance, underside heights/warpage and assembly remain separate. No physical collision/fit or fabrication pass is asserted. Manufacturing HOLD remains.

```sh
python check-clearance.py /path/to/layout-zero-clearance.circuit.json clearance.json
```
