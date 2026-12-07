#!/bin/bash
# repairpass.sh in.json out.json : one repair pass (repair.py + negotiate REPAIR) on top of in.json
S=/tmp/claude-0/-home-user-pixel-dash/8ccaf2de-efad-5268-845b-44b8c46ecc6a/scratchpad; H=$S/h55/source/pipeline/module/hdmi
cd $H; python3 repair.py $1 2>&1 | tail -30
rm -f $2
KEEP_COPPER=$1 REPAIR=$H/repair-tasks.json COPPER_OUT=$2 ITERS=${ITERS:-10} python3 negotiate.py ../../../../index.circuit.json > $2.log 2>&1
grep -E "^round|failed now|^conflicting|^failed|Error|Traceback" $2.log | tail -5 | cut -c1-400
