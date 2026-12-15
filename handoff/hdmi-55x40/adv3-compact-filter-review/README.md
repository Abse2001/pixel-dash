# Compact retained ADV3.3 filter review — no adoption

The exact XFL3012-103MEC is a credible *mechanical candidate* for the one
remaining10µH ADV3.3 filter. It preserves inductance and is much smaller than
the conditional XGL5030 proposal. Primary pages1/2 were downloaded, hashed and
visually inspected. Maximum body is3.2×3.2mm, mounted height1.3mm; the drawing
permits another.13mm before mounting. The recommended two lands are1×2.9mm,
2.03mm centre pitch. No stencil/mask process or mated clearance is inferred.

This is not a native substitution. L_ADV_3 still has its held owner, and the
combined95-part power contract remains unchanged. The actual source input must
be CARRIER_LDO_3V3 before the limiter, not RAW. Only this3.3V branch is reviewed;
the three1.8V LC filters are superseded by the separate quiet-star proposal.

`screen.py` replays192 bounded linear cases using the existing carrier corner
contract, two L corners, four effective-C hypotheses, two copper-temperature
sensitivities, both source voltage corners, three startup/load cases and two
series-resistance options. The source interval3.284324..3.364829V is taken at
the PRE-limiter output, not the lower loaded-carrier endpoint. It retains the
5mA engineering allocation plus71.6µA downstream divider reserve. These are
requirements/allocations, not universal manufacturer current or hot-C limits.

The bare compact LC is lightly damped and the ideal instantaneous-source stress
produces a modeled startup peak above the3.45V ceiling. This is not a prediction
of the real LT3041 ramp: the source/ramp, nonlinear clamps, parasitics and actual
load behaviour are outside the model. It demonstrates why DC fit alone cannot
qualify the replacement. A10Ω series resistor overdamps all declared cases and
settles within.351µV of its modeled final value after2ms, but is **rejected**:
the lowest final voltage is3.231345V,7.13mV below the independently reviewed
existing PG worst threshold; an ideal sustained short would dissipate1.132W
in the0402 resistor. A normal pulse chart does not cover that sustained fault.
No extra load switch, PG change, series resistor or capacitor is silently added.

Replay with Python3.12/NumPy/SciPy:

```sh
python screen.py REPO/handoff/hdmi-55x40/carrier-ldo-candidate/voltage-thermal-contract.json linear-screen.json
```

The script authenticates the source contract and records its own hash. The
manufacturer facts identify precise drawing revisions,25°C-only electrical
rows and typical/reference quantities. Small nominal clearances and copper
DCR temperature extrapolations do not establish hot rating, saturation,
mounted thermal, receiver noise or startup qualification. Keep the held input
until a single source/PG/damping/fault/footprint change passes peer review,
actual native/CAM gates and the residual physical tests. Manufacturing HOLD.
