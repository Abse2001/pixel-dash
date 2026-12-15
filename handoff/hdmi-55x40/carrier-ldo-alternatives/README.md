# Independent carrier-regulator alternatives: conditional DC window

This is a source-level alternative review. It changes no native, source netlist, layout or assembly option. The original recovered board and all incomplete AUX revisions retain their own identities. Power-agent component, footprint, capacitance, startup and thermal work must be integrated and verified before any adoption.

| Part | Primary evidence used | Decision |
|---|---|---|
| LT3045 RevD | Full-range SET current 98–102 µA; offset ±2 mV. Reverse-current protection described. | Rejected for this carrier path: even a perfect resistor leaves no valid nominal setpoint interval. The ±1% initial headline cannot replace full-range limits. |
| TPS73601 RevX | Reverse blocking requires EN low before input removal; adjustable FB also has a reverse path. | No autonomous-collapse solution; bare replacement rejected. |
| LT3041 RevA | Full-range SET current 99–101 µA; offset ±2 mV. Output-to-input blocking described for input grounded/open/intermediate. | Conditional scalar DC window exists. Exact parts, minimum load, stability, startup, thermal and native checks remain open. |

Primary PDFs were downloaded from manufacturer sites and the relevant electrical/protection/ordering pages were inspected. LT3041 pages3/30/36 were also rendered and visually reviewed. `source-review.json` binds bytes and URLs; copies of manufacturer PDFs and renders are not republished. Reverse leakage table test conditions must not be extended to unlisted temperature/SET configurations. Functional reverse protection is distinct from a guaranteed leakage ceiling for every board state.

The arithmetic corrects a path allocation: **216 mA** (200 mA external plus 16 mA internal buffers) passes through the 135 mΩ switch, whereas **200 mA** passes through the single 90 mΩ carrier contact. Adding 2 mV PCB allocation gives **49.16 mV**, not 47 mV. Omitting the buffer load overstated low-side margin by 2.16 mV. The power worker was notified; archived earlier results remain historical rather than silently rewritten.

`screen-corners.py` computes source-reference extrema and signed carrier margins. For LT3045, the required perfect-resistor interval is empty before adding resistor error, ripple or transients. For LT3041, an explicitly allocated ±0.15% resistor total deviation leaves a nominal-resistance interval approximately **33.066–33.420 kΩ**. That allocation is not a new vendor guarantee. It must be backed by selected initial tolerance, TCR, stated load-life test duration and leakage/layout evidence.

With that allocation, 33.2 kΩ gives about 13.21 mV low and 22.27 mV high remaining margin. A derived 33.2432 kΩ nominal balances the margins near 17.5 mV. This last number is an optimization target, not an asserted single-part MPN. The power agent is independently developing an exact series-resistor implementation and reviewing its documented lifetime conditions.

The corner screen uses full-range reference/offset rows directly. It does not turn typical line/load numbers into extra guarantees. It assumes the retained 2 mV PCB allocation; it is not a new common-native DC solution. No dynamic deviation, output-capacitance/ESR/ESL, contact temperature, reverse leakage, startup, fault-current or thermal pass is claimed. The regulator's specified minimum DC load also requires an upstream bleeder; placing it after the limiter would consume the tight external current budget.

Reproduce the arithmetic with standard Python:

```sh
python screen-corners.py corner-screen.json
```

The source/component producer and integrated native must later use the same reviewed architecture; neither the prior precise buck nor the TPS7A52 proposal is silently promoted. The fabrication and hardware gates remain on HOLD.
