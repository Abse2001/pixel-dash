# MS7210 whole-board simulation walkthrough

Public: https://abse-ms7210-simulation-lab-55x40.absesoftwaredev.chatgpt.site/

Original routed 55 × 40 mm AM3354 / DDR3L / MS7210 native `4f2e744a…` and checked rotation-corrected order files are unchanged. This site follows the supplied Claude reference's blue/gray palette, Inter/Spectral typography, black anchored tooltips, rectangular Steps, proportional stack cutaway, portrait board/white detail card, dark animated eye panels and saved-rate controls. Its numbers come from this board's evidence, not the RK3566 report.

It presents 528 freshly recomputed conditional channel cases across 12 new channel groups, plus 12 retained HDMI cases/four groups. There are source-bound lazy eye assets for every fresh case. Other checks separately expose 17 power rails, 96 analytic controls/bias cases, 393 static coupling sensitivities and 110 real firmware-entry-point checks. The DDR study uses 174 saved kernels for 1,218 derived case/rate evaluations and 42 displayed worst points; it performs zero new channel solves. Write RTT controls do not change the common RTT-off read cases or actual 800 MT/s firmware.

All 206 physical nets are inventoried; 196 routed net groups are visible in the simplified board drawing. Pours and some via/pad-only nets are not fictionalized as paths. Moving dots illustrate route selection, not an electromagnetic wavefront. Eye animation reveals/cycles saved computed data. There is no fabricated intermediate PVT solution, new receiver mask or physical speed limit.

Browser code verifies source receipt hashes before showing results and fails closed on invalid inventory, waveform, lazy-eye or DDR-rate bindings. Nonchannel checks receive no eye or channel bar. Source hashes establish identity, not physical validity; independent numerical/geometry admission is preserved separately.

## Validate

```sh
python admit-data.py --web web --output /tmp/ms7210-data-admission.json
cd test-tools
npm ci --ignore-scripts --no-audit
cd ..
node test-final-renderer.mjs "$PWD/web" /tmp/ms7210-renderer-check.json
```

DOM/canvas stubs check data binding and controls; they do not prove visual layout. Actual live browser QA and HTTP asset-byte parity are recorded in `publication.json` and related receipts. Initial managed local preview failed its relay; no substitute preview daemon was started. Publication uses the existing public Sites project, source repository and audience.

See [whole-board engineering evidence](../whole-board-verification/) for the repaired channel archive, actual execution/peer receipts and reproduction limits. No order, payment, vendor contact, new quote, merge, force-push or copper/chip change was performed. Mounted timing, real return/PDN and nonlinear silicon behavior, thermal, DDR stress, HDMI and boot still need physical evidence.
