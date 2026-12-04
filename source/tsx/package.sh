#!/bin/bash
# Assembles the tscircuit package of the module in <dir>: index.tsx (the board, built by tscircuit from source),
# board-data.json, the part files it imports, and the fab, SI and build files beside them.
# Usage: module/tsx/package.sh <dir>     (run module/tsx/gen.ts first)
set -e
cd "$(dirname "$0")/../.."
D=$1; mkdir -p "$D/imports" "$D/source" "$D/si" "$D/fab"
cp am3354/imports/{AM3354BZCZD80,MT41K512M16VRP_107_IT_P,TMK063ABJ104KP_F,RC0201FR_07240RL,A_0402WGF499JTCE}.tsx \
   imports/{CL05B104KO5NNNC,CL10A106KP8NNNC,A_0402CG150F500NT,A_0402WGF1001TCE}.tsx \
   module/imports/{TXM24M0004322DBCDO00T,CL05A105KA5NQNC,DF40C_100DP_0_4V_51_,power-parts}.tsx "$D/imports/"
sed -E 's#from "\.\./\.\./(am3354/)?imports/#from "./imports/#; s#from "\.\./imports/#from "./imports/#' module/tsx/index.tsx > "$D/index.tsx"
cp module/tsx/board-data.json "$D/"
printf '{"mainEntrypoint":"index.tsx","alwaysUseLatestTscircuitOnCloud":false}\n' > "$D/tscircuit.config.json"
cp module/README.md module/power-results.txt "$D/"
cp -r module/fab/. "$D/fab/"
cp module/si/*.py module/si/*.txt module/si/README.md "$D/si/"
mkdir -p "$D/source/tsx" "$D/source/ddr"
for f in build.tsx check.ts export.ts geom.ts plan.ts planes.ts route-signals.ts route.sh make.sh layers.py irdrop.py irdrop3d.py hs_loop.py plot.py plot-planes.py power-balls.json; do cp "module/$f" "$D/source/"; done
cp module/tsx/{gen.ts,index.tsx,render.ts,package.sh} "$D/source/tsx/"; cp module/ddr/*.py "$D/source/ddr/"
mkdir -p "$D/source/cm4"; cp module/cm4/*.py module/cm4/*.json "$D/source/cm4/"
mkdir -p "$D/source/power"; cp module/power/ee2pads.py module/power/fp_*.json "$D/source/power/" # the power parts' land patterns (EasyEDA footprints by LCSC number) and their converter
rm -f "$D/index.circuit.json"
