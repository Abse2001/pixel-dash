#!/bin/bash
# finish.sh <copper.json from the router> : repair pour splits, verify, apply, build, check, SI
set -u
S=/tmp/claude-0/-home-user-pixel-dash/8ccaf2de-efad-5268-845b-44b8c46ecc6a/scratchpad
H=$S/h55/source/pipeline/module/hdmi
M=$S/h55/source/pipeline/module
IN=$1
cd $H
echo "== repair: pour splits"
python3 repair.py $IN 2>&1 | tail -20
NT=$(python3 -c "import json;print(len(json.load(open('repair-tasks.json'))['tasks']))")
if [ "$NT" != "0" ]; then
  rm -f $S/copper_final.json
  KEEP_COPPER=$IN REPAIR=$H/repair-tasks.json COPPER_OUT=$S/copper_final.json ITERS=12 python3 negotiate.py ../../../../index.circuit.json > $S/repair_route.log 2>&1
  grep -E "round|failed|conflicting|Error|Traceback" $S/repair_route.log | tail -6
  [ -f $S/copper_final.json ] || { echo "REPAIR ROUTING FAILED - stopping"; exit 1; }
else
  cp $IN $S/copper_final.json
fi
cp $S/copper_final.json $H/copper.json || exit 1
echo "== verify"
python3 verify.py $H/copper.json 2>&1 | tail -15
python3 $S/overl.py $H/copper.json
echo "== apply + build"
cd $M
python3 hdmi/apply.py 2>&1 | tail -2
bun build.tsx > $S/build_final.log 2>&1; grep -E "^error|FAIL" $S/build_final.log | head -5
echo "== checks"
python3 check-ddr-measured.py 2>&1 | tail -3
python3 check-rendered-freeze.py 2>&1 | tail -2
bun check.ts > $S/check_final.log 2>&1; grep -c "^PASS" $S/check_final.log; grep -v "^PASS" $S/check_final.log | cut -c1-400 | tail -20
echo "== SI"
cd $M/si && python3 lcd_si.py 2>&1 | grep -E "worst skew|verdict|TMDS:|intra-pair|NOT ROUTED|PASS|FAIL" | tail -14
