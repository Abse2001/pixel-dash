# Reference-matched interactive simulation walkthrough

Current public site: https://abse-ms7210-simulation-lab-55x40.absesoftwaredev.chatgpt.site/

Site source commit `7aa00d0a4d62234f01ce223d25171aa06fcd78b9`, public version 5. The original routed board, numerical case metrics, checked order files and result receipts remain unchanged. This revision implements the user's requested experience after directly opening and inspecting the reference: https://claude.ai/artifact/WYS28RoeVTQS7L5pTjnXcN . Its old RK3566 counts, hardware claims and RAM data are not reused.

## What is implemented

- The reference's six-part walkthrough, serif headings, statistic row, pill navigation, pale alternating sections and tools sequence.
- Directly observed primary blue `#1d2bd8`, pale background `#f4f5f8`, text `#14110f`, Inter body and Spectral headings. Fonts are bundled with their SIL Open Font License files. Eye plots use a dark background, blue traffic, gold worst-case bounds and a red reference guide.
- Actual original-board copper: 21,181 saved trace segments, pads and vias, four selectable HDMI groups, six layer filters, zoom/fit and animated paths. Pad rectangles and moving dashes simplify the drawing; this is not a CAM or field-animation result.
- Four result bars with selectable eye height / crossing width; lane selection updates the board, computed step plot and eye panel.
- Twelve computed eye views with three-corner slider, play/pause, animated traffic reveal and cycling of saved corners. PRBS-7 data overlays and alternating clock overlays are derived from the frozen voltage steps. Pattern bounds include the existing HDMI-only XT estimate. Plot layers can be toggled.
- Actual four-channel ngspice comparisons, calibrated controls and explicit physical/model limits. No new DDR, power, boot, mode sweep or bench evidence is invented.

## Eye derivation and limits

`build-explorer.py` reads the frozen sibling `new-board-simulations` directory. It checks all 12 source result and waveform SHA-256 bindings, retains the original metrics exactly, and uses linear step superposition to draw 32 traffic traces per case at 201 time points. The clock uses alternating bits, not PRBS traffic. The gold envelope follows the already reviewed default-tap timing-cursor geometry. An analytic ideal-step/pulse display control checks superposition signs and baseline. The derivative receipt is `web/data/explorer-provenance.json`.

This is a presentation derivative, not a new channel simulation, actual MS7210 IBIS eye, measured connector waveform or HDMI compliance test. The red guide is illustrative; the stored combined score is width-converted and is not vertical voltage margin. Blue traffic has no random physical noise injected. Gold bounds include declared HDMI-only XT; real chip/cable/return-path uncertainties remain.

Regenerate only the derivative assets in a fresh directory:

```sh
python3 build-explorer.py --evidence ../new-board-simulations --out /absolute/fresh/eye-data
```

Python with NumPy is required; no solver or browser runtime is needed. The resulting `board.svg`, `explorer.json` and `explorer-provenance.json` should match the archived hashes under the pinned environment. Original stock/corrected numerical outputs remain in their own frozen evidence tree.

## Portable serving and verified publication

`web/` is the exact public static content. Six small receipt/schema symlinks resolve existing sibling evidence. Stage with dereferenced downloads before serving or uploading:

```sh
python3 stage-walkthrough.py --stage /absolute/fresh/ms7210-site
python3 -m http.server 8767 --bind 127.0.0.1 --directory /absolute/fresh/ms7210-site
```

`stage-walkthrough.py` verifies all 21 actually served file hashes against `publication.json`, all 12 source-bound metrics and display shapes, then materializes a self-contained static directory. It does not publish or run simulations. The Site's tracked hosting manifest remains `.openai/hosting.json` with the original project ID and `static.directory=dist`.

The official managed preview relay timed out on port 4173; no substitute preview daemon or browser runtime was installed. Native Sites publication succeeded, and QA was performed on the live public page using the existing cloud browser. Desktop rendering, palette/fonts, lane/corner/metric controls, layer filtering, zoom and actual changing animation frames were observed. Browser viewport resizing was unavailable; responsive CSS is implemented, but no new mobile-browser pass is claimed. Prior initial-dashboard mobile receipts under `../simulation-site/qa` apply to that earlier UI only.

`publication.json` records the terminal successful deployment and live byte parity for all 21 files. `qa.json` records the observed UI checks. `previews/eye.jpg` is the actual live paused TX2 weak/heavy screenshot. The earlier dashboard source and receipts are preserved separately in `../simulation-site` and Git history.
