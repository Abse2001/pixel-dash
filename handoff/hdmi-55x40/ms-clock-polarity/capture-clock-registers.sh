#!/bin/sh
# Read an already-active tilcdc through its existing kernel debugfs API.
set -eu
node=${1:?Usage: capture-clock-registers.sh /sys/kernel/debug/dri/N}
case "$node" in /sys/kernel/debug/dri/*) ;; *) echo 'Use an existing DRM debugfs directory' >&2; exit 2;; esac
minor=${node##*/}
case "$minor" in ''|*[!0-9]*) echo 'Invalid DRM minor' >&2; exit 2;; esac
[ -r "$node/name" ] && grep -q '^tilcdc' "$node/name" || { echo 'Not a tilcdc debugfs node' >&2; exit 2; }
device=/sys/class/drm/card${minor}/device
[ "$(cat "$device/power/runtime_status")" = active ] || { echo 'Refusing register read: LCDC is not already runtime-active' >&2; exit 2; }
[ -r "$node/state" ] && [ -r "$node/regs" ] || { echo 'Missing existing DRM state/tilcdc regs API' >&2; exit 2; }
state=$(cat "$node/state")
printf '%s\n' "$state" | grep -q '^[[:space:]]*active=1$' || { echo 'No active DRM CRTC; do not enable it from this helper' >&2; exit 2; }
[ "$(cat "$device/power/runtime_status")" = active ] || exit 2
printf '# MS clock readback; record board/image ID, time and probe context separately\n'
printf '# kernel: '; cat /proc/sys/kernel/osrelease
printf '# DRM identity: '; cat "$node/name"
printf '# DRM state\n%s\n# tilcdc register dump\n' "$state"
# The driver takes a runtime-PM reference around the dump. No register writes here.
cat "$node/regs"
