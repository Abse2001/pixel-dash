#!/bin/bash
# Runs tscircuit's own checks on the TSX project (index.tsx) and fails on any short, any DRC error from the build, or
# any error the other checks report. Each check's output is kept in checks/tsci/<name>.txt.
#   tsci build                      the board, its DRC (routing, placement, netlist, pin specification) -> dist/
#   tsci check shorts               copper groups of different nets that touch (Gerber bitmap, all six layers)
#   tsci check netlist | source | pin_specification | placement | schematic-placement
# Usage: source/pipeline/module/tsx/tsci-checks.sh          (from anywhere; runs at the repository root)
# One tsci build at a time: the board takes a few minutes and several GB of memory to build.
set -u
cd "$(dirname "$0")/../../../.."
TSCI=${TSCI:-node_modules/.bin/tsci}
OUT=checks/tsci; mkdir -p "$OUT"
fail=0
run() { # name, command...
  local name=$1; shift
  echo "== $name: $*"
  "$@" > "$OUT/$name.txt" 2>&1; local code=$?
  echo "   exit $code; output in $OUT/$name.txt"
  return $code
}
# 1. build: circuit JSON with tscircuit's DRC records (errors are counted below, not ignored)
run build "$TSCI" build index.tsx --ignore-errors || fail=1
CJ=dist/index/circuit.json
[ -f "$CJ" ] || { echo "no $CJ"; exit 1; }
bun -e '
const cj = await Bun.file(process.argv[1]).json()
const errs = cj.filter((e) => e.type.endsWith("_error"))
const warns = cj.filter((e) => e.type.endsWith("_warning"))
const count = (xs) => Object.entries(xs.reduce((m, e) => ({ ...m, [e.type]: (m[e.type] ?? 0) + 1 }), {}))
console.log(`build: ${errs.length} errors, ${warns.length} warnings`)
for (const [t, n] of count(errs)) console.log(`  error   ${n} x ${t}`)
for (const [t, n] of count(warns)) console.log(`  warning ${n} x ${t}`)
for (const e of errs.slice(0, 40)) console.log(`  - ${e.type}: ${(e.message ?? "").slice(0, 300)}`)
process.exit(errs.length ? 1 : 0)
' "$CJ" | tee "$OUT/build-drc.txt"; [ "${PIPESTATUS[0]}" = 0 ] || fail=1
# 2. shorts, on the built circuit JSON (the same board, not built again)
run shorts "$TSCI" check shorts "$CJ" || fail=1
grep -q "^No shorts detected" "$OUT/shorts.txt" || fail=1
# 3. the source-level checks (each builds the circuit without the PCB)
for c in netlist source pin_specification schematic-placement; do
  run "$c" "$TSCI" check "$c" index.tsx || fail=1
  if grep -qE "^Errors: [1-9]" "$OUT/$c.txt"; then fail=1; fi
  head -3 "$OUT/$c.txt" | sed 's/^/   /'
done
# 4. placement, on the built circuit JSON
run placement "$TSCI" check placement "$CJ" || fail=1
if grep -qE "^Errors: [1-9]" "$OUT/placement.txt"; then fail=1; fi
head -3 "$OUT/placement.txt" | sed 's/^/   /'
echo
[ $fail = 0 ] && echo "tsci checks: PASS" || echo "tsci checks: FAIL (see $OUT/)"
exit $fail
