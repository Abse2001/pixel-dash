#!/bin/bash
# Rebuilds the compute module (CM4 form factor) from the verified DDR block (ddr-route/out/module9) to fabrication files.
set -e
cd "$(dirname "$0")/.."
export PCB_PYTHON="${PCB_PYTHON:-python3}"
# Frozen layout replay: retain the published DDR core, bypassing, connector routes and planes.
# Controlled non-DDR layout changes must pass check-ddr-freeze.py before replacing these inputs.
"$PCB_PYTHON" module/check-ddr-measured.py   # measured DDR freeze (HDMI board; replaces the box digest)
"$PCB_PYTHON" module/cm4/cm4map.py module/fab
bun module/build.tsx               # module/dist/module.circuit.json
bun module/check.ts                # whole-board check
bun module/export.ts               # module/fab: gerbers, drills, BOM, pick-and-place, pin map
"$PCB_PYTHON" module/layers.py     # module/fab/views/*.png
