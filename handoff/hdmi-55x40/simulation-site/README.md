# Published MS7210 simulation site

Live site: **https://abse-ms7210-simulation-lab-55x40.absesoftwaredev.chatgpt.site**

Board link: https://abse--am3354-ddr3-module-v0-9-4-hdmi-order.tscircuit.app/

This is the deployed static presentation for the original AM3354 + DDR3L / MS7210 55 × 40 mm board, native SHA256 `4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6`. It shows 12 newly executed engineering scenarios with actual step-response arrays and keeps four retained quick-regression lanes separate. Completed means model execution, not physical or HDMI-compliance qualification. The width-converted comparison score is explicitly **not vertical voltage margin**. No physical eye, DDR, power, boot or thermal result is invented.

## Final publication and earlier QA

`public-site-receipt.json` is the coordinator's preserved deployment receipt: public deployment succeeded; site source commit `0769897885e4900feb87af9cde433572c04015d3`; live browser verification recorded 12 results; nine served files were byte-checked against that site commit. The final dataset SHA256 is **`0c3d8bf1d154f20e800dbe7e839b9d055a90c2d65594d060496a5d412fb33cda`**. This curation independently matches all nine local archived assets to those receipt hashes; it does not claim to have repeated the coordinator's live browser test.

`qa/fresh-ui-check.json` tested the earlier dataset SHA256 **`5606bca08516f61da614a5a7fb3617224bd18606d1b0dff3200084f48489f455`**: 12 completed cards/step plots, four historical lanes, explicit nonphysical/score limits, desktop 1440 px/mobile 390 px without overflow and four verified downloads. The final dataset subsequently changed the board publication URL/label and dataset build time. Do not relabel that earlier QA as a newly executed final-data test. Final fresh run rows are independently equal to the sibling preserved `dashboard-bridge.json`. `qa/data-validation-check.json` is the earlier renderer validation-control receipt. The two small previews show the earlier publication label; they are illustrative QA screenshots, not screenshots of the final public deployment.

## Reproduce the deployed static entry point

```sh
python stage-site.py
python stage-site.py --stage /absolute/fresh/ms7210-static-site
python -m http.server 8767 --bind 127.0.0.1 --directory /absolute/fresh/ms7210-static-site
```

The first command verifies exact local served-file/download hashes and the 12-run sibling bridge. Staging materializes a self-contained copy with byte-identical final HTML/CSS/JS/data/downloads; it performs no simulation, networking or publication. `index.html` is the real entry point. All runtime assets are relative and have no framework, external font, analytics or credentials. Data refreshes every 30 seconds. The schema is `data/schema.json`.

`downloads/` contains relative symlinks to the existing [new simulation evidence](../new-board-simulations/README.md) and [retained quick results](../prototype-order/evidence/si-final/README.md). This avoids another copy of numerical receipts. Keep the handoff siblings together, or use `stage-site.py` to materialize the download bytes before hosting elsewhere. Fresh `new-ms-screen.json` SHA256 remains `957eee3d32a7310693fce8d0dfe4cdf2e833c906c0f156f27a5807cf32e3f7a3`.

`build-data.py` is the exact original dashboard data-assembly source, preserved for provenance. It does not run solvers, but its original workspace-specific fresh-attachment guard and regenerated time/source-revision fields mean running it directly in this frozen tree is **not** the byte-identical-publication reproduction path. Use `stage-site.py` above for that. To recompute model results use the sibling simulation directory's portable staging/run instructions; the dashboard never replaces their assumptions, sources or cursor controls.

No transient browser tooling/logs, profile, solver dump or duplicate fresh-results payload is retained here. This curation performed no commit, push, contact, order or deployment. Root owns publication and Git integration. The Claude visual-reference link could not be read; no exact visual-match claim is made.
