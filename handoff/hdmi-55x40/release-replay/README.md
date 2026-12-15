# Fresh-environment release replay

Manufacturing HOLD. Source baseline: `8f68e73f381c631ee3cd705da96f59867f87c9e4`.

The exact engineering delta named by the parent README is absent from that Git tree. These checks therefore bind source and archived evidence only; they do not replay the current mounted board.

`static-replay.json` records hashes and checks. Linux DTS and the DTS added by the U-Boot patch are identical. Shell syntax passes for the build script, transmitter initializer and boot service. `ms7210-init --dry-run --bus 0` emits all 50 register writes. Without `--bus`, the dry run correctly stops because the host lacks the board's i2c-hdmi bus.

The archived `bsp-incremental-evidence.tar.gz` Linux DTB decodes with dtc. Contrary to the main handoff's older sentence, the baseline `verify.py` already explicitly expects fast DATA9/10/13 and slow slew on the other LCD pins. A fresh image now passes that verifier; see the completion record below.

The real entry point was invoked with `JOBS=2 ./software/am3354-cm4/build.sh /workspace/hdmi-release-build`. Its pinned Buildroot download passed SHA-256 and configuration completed; the first attempt then stopped for missing cpio, rsync and bc (see log). The package helper was unavailable. Packages cpio, rsync, bc, device-tree-compiler and libpopt0 were downloaded from the environment's configured Debian snapshot using a workspace-local APT index and extracted without privileged changes. The entry point resumed with `/workspace/hdmi-host-tools/root/usr/bin` prepended to PATH and `/workspace/hdmi-host-tools/root/usr/lib/x86_64-linux-gnu` in LD_LIBRARY_PATH. It has advanced into host compilation. The coordinator must record final status from `/workspace/hdmi-release-build-resumed.log` and the actual `verify.py` receipt; this checkpoint does not assert a completed image.

## Electrical and thermal gates

Obtain guaranteed MS7210 pin 51 VIH/VIL, timing, input admittance and powered/unpowered clamp limits for both supply voltages. Then measure at 74.25 MHz with the actual fitted termination, pin-51 local ground, LCD timing and local DVDD under correlated switching. Include instrument loading/de-embedding and the external clamp at 3.3 V. Sample characterization alone cannot establish guaranteed production corners.

The archived 1.8 V screen predicts 129.1402 C at 85 C ambient against a 125 C junction limit: negative 4.1402 C margin. At the same modeled rise, 80.8598 C is the zero-margin ambient; this is arithmetic sensitivity, not a qualified operating limit. Mounted copper, enclosure, dissipation, effective thermal resistance, tolerances and transient loading remain unverified. The fitted TLV75518PDRVR must not silently become the separate TPS7A2618DRVR trial. That trial grounds pin 5 and still requires mounted thermal/transient checks. Also retain the narrow 3.3 V load headroom as an open dynamic/thermal concern.

Release requires exact restored geometry and matching assembled/copper/CAM receipts; fitted PCLK and full-path TMDS qualification; regulator mounted thermal and transient evidence; and actual board boot, DDR PHY calibration and stress logs. No image was written to physical media and no hardware was tested here.

## Completed software build

The resumed original entry point completed with exit code 0, including the actual `verify.py` and final XZ compression. `bsp-validation.json` records every static check and current source hash. `completed-build-receipt.json` binds Buildroot, toolchain/source archives, host packages, generated configurations and output hashes. `build-completed.log.gz` preserves the complete build log. XZ integrity and decompressed image hash match passed. The uncompressed image is 202,375,168 bytes with SHA-256 `e7aa3d356439a20fb034695571f0811b7048fed93080807ba2284c93b4900567`; images remain local under `/workspace/hdmi-release-build/output/images/`.

The exact tested compressed image is archived here as `hdmi-engineering-NOT-HARDWARE-BOOTED.img.xz` (6,305,060 bytes, SHA-256 `1549cb9ee9e2c000752ff459467c90b3dd7cb5f205f0d5ada21edfd0d924c470`). The target content review found no credential paths or private-key markers; the image retains the public BSP's empty prototype root password. It has never been booted on hardware. The raw image and build tree are excluded from Git.

`BR2_REPRODUCIBLE` is not enabled. This is a repeatable procedure from pinned inputs, with timestamp observations recorded; byte-for-byte reproducibility across independent full builds has not been established. Do not equate successful cross-compilation and static image checks with a hardware boot, physical PCLK qualification or mounted regulator thermal evidence.

`check-mounted-readiness.py mounted-evidence-template.json` intentionally exits 1 because physical records and guaranteed receiver limits are missing. Its required schema is fixed in code; input field lists cannot relax it. This tool checks evidence completeness and file integrity only; engineering review of the actual measurements and their uncertainties remains necessary.
