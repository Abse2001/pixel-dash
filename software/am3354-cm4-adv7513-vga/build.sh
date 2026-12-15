#!/bin/sh
set -eu
board_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
work_dir=${1:?Usage: build.sh /absolute/path/to/build-work}
case "$work_dir" in /*) ;; *) echo 'Use an absolute build directory' >&2; exit 1;; esac
mkdir -p "$work_dir"
archive="$work_dir/buildroot-2025.02.20.tar.xz"
if [ ! -f "$archive" ]; then
 curl --fail --location --retry 3 -o "$archive" https://buildroot.org/downloads/buildroot-2025.02.20.tar.xz
fi
printf '%s  %s\n' fa79fa606387b3d485a6cfd30eb2302b2cc30775ffb668f2a1269ff4c9674b6b "$archive" | sha256sum -c -
if [ ! -d "$work_dir/buildroot-2025.02.20" ]; then tar -xf "$archive" -C "$work_dir"; fi
make -C "$work_dir/buildroot-2025.02.20" O="$work_dir/output" BR2_EXTERNAL="$board_dir" am3354_cm4_defconfig
make -C "$work_dir/buildroot-2025.02.20" O="$work_dir/output" -j"${JOBS:-4}"
python3 "$board_dir/verify.py" --output "$work_dir/output"
xz -T"${JOBS:-4}" -c "$work_dir/output/images/sdcard.img" > "$work_dir/output/images/sdcard.img.xz"
