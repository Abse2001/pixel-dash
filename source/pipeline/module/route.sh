#!/bin/bash
# Reuse the published connector copper while the DDR timing layout is frozen.
# Controlled edits outside the protected area must pass check-ddr-freeze.py.
set -e
cd "$(dirname "$0")/.."
python3 module/check-ddr-freeze.py
printf '%s\n' 'Keeping the published routes.json; automatic connector rerouting is disabled.'
