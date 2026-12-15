# Original MS103 verifier restored without a rebuild

The earlier failed entry-point attempt is preserved. It stopped because the
old Linux build directory had been removed, not because the image differed.
The unchanged verifier has now actually passed **all103 checks**, with its
entire fresh validation JSON **byte-identical** to the retained completed
MS103 report (SHA179095edc3321e75ceb0bd5033b8741890111d57aed63059de2efbca71667e4b).
No source, circuit, image, original output or compiler invocation changed.

The restored view contains only inputs the verifier actually reads: retained
hash-pinned MS Linux configuration and DTS, actual retained MS zImage,
retained MS U-Boot source/config/compiled artifacts, host tools and rootfs,
plus an explicitly **derived embedded-kallsyms table**. That table is not
represented as the deleted original linker-map bytes. The verifier's linked
`sdhci_omap_probe` property is supported by symbols recovered from the actual
MS zImage, not an invented minimal map or symbols borrowed from ADV.

Pinned public extractor: `vmlinux-to-elf==1.4.0`, wheel
e39db53723ae97f8fa45cae3626224212b382fef1318564b20ac3a7355530097;
`peewee==4.5.3`, wheel
4c5db9d2a3c4ae9a5725b229c29af51dbd063193f3a6c03b837974a90e44548c.
`recover-ms-symbols.py` extracts these unmodified wheels into a temporary
directory and runs the actual extractor. For these gzip kernels it needs no
other optional decompression backend. Download using `python -m pip download
--no-deps --only-binary=:all:` with those exact versions, then verify hashes.

Independent holdout first:25983 recovered address/type/name triples all
exactly match the known ADV kernel's real44963-row linker map. Removing the
required symbol from that map is rejected. ADV is used only to validate the
extractor. The actual MS kernel hash67285ecd… produces its own25864 symbols;
`sdhci_omap_probe` is `c054b4c8 t`, distinct from the ADV `c0550840 t`.
The MS derived table is archived compactly as `ms103-derived-kallsyms.gz`;
its decompressed SHA is5f4d2eb14cfc1a8506a1f2679bdcef750d1bc9154d1a4d4c0adbb0e5c2bb39e7.
The exact retained MS Linux config is also archived compressed. No host logs,
toolchain dumps, full build trees or new images are included.

`replay-ms103-retained.py` pins checker, completed report, all15 software
sources, config, DTS, actual image artifacts and the full derived symbol
table before staging read-only symlinks into a new shadow directory. It runs
the unchanged canonical verifier and requires both103 passes and full report
byte identity, then confirms every original image-directory file unchanged.
A forged one-line symbol map containing only the desired symbol is rejected
before staging. Recipes and exact results are in the two scripts,
`ms-symbol-recovery.json`, `ms103-restored-verifier-replay.{json,log}` and
`ms103-replay-negative.json`.

Example local replay (use fresh output paths):

```sh
python recover-ms-symbols.py --extractor /path/to/vmlinux_to_elf-1.4.0-py3-none-any.whl --peewee /path/to/peewee-4.5.3-py3-none-any.whl --holdout-image /workspace/hdmi-adv-bsp-build/output/images/zImage --holdout-map /workspace/hdmi-adv-bsp-build/output/build/linux-6.12.117/System.map --ms-image /workspace/hdmi-release-build/output/images/zImage --output /tmp/ms-symbols.kallsyms --receipt /tmp/ms-recovery.json
python replay-ms103-retained.py --repo /workspace/hdmi-baseline --ms-output /workspace/hdmi-release-build/output --retained-linux /workspace/hdmi-release-build/retained-linux-build-source --symbols /tmp/ms-symbols.kallsyms --shadow /tmp/ms103-shadow --receipt /tmp/ms103-receipt.json --log /tmp/ms103.log
```

This repairs the static verifier entry point for unchanged engineering bytes.
It establishes no hardware boot, DDR calibration, pin51 guarantee, thermal
qualification or manufacturing approval. No rebuild or disk reclamation was
needed. New software changes would require a matching real build and image.
