# AM3354 CM4 0.8.4 prototype downloads

**No assembled module has booted Linux yet. DDR PHY calibration and hardware
qualification are required.** These artifacts pass 87 static/build checks.

- `am3354-cm4-linux-prototype-0.8.4.img.xz`: decompress and write to microSD.
- `am3354-cm4-boot-recovery-0.8.4.tar.xz`: MLO, bare SPL, U-Boot, Linux, DTB and instructions.
- `bsp-validation.json`: exact artifact hashes and build/image checks.
- `SHA256SUMS`: download checksums for those three files.

Use GitHub's **Download raw file** button for each binary. Verify checksums
before writing a card. Follow [the voltage selection, UART, recovery and first-board
instructions](../../am3354-cm4/README.md).

The [BSP source and pinned build recipe](../../am3354-cm4/) fetch the verified
upstream source releases and apply the board patches. `source-manifest.csv`
and `licenses/` retain the target-package source/version and license records
collected by Buildroot. The external Bootlin toolchain is specified by the BSP.
No software binary or license/report file is uploaded to tscircuit.
