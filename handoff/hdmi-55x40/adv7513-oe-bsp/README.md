# ADV7513 diagnostic BSP: compiled optional video request, no default opt-in

The real `software/am3354-cm4-adv7513-vga/build.sh` entrypoint completed successfully after kernel and U-Boot directory-clean/repatch, using source checkpoint `918e5d87d34d73f25c0f28053ad1f00e8b7f4865`. **124/124 compiled/on-image checks pass.** All 20 external-tree source files match the validation receipt exactly. This remains a separate ADV7513 diagnostic variant; the canonical MS7210 source and its earlier103-check image are unchanged.

The new optional DRM GPIO hook handles active-low request polarity and enable/disable/error cleanup. A source review found recovery work was queued on system_wq while teardown flushed only the private queue; teardown now cancels that work after shutdown and before CRTC cleanup, outside its locks. GPIO-write errors are handled or logged, with no claim that a failed write establishes a physical-high line. See `software/am3354-cm4-adv7513-vga/VIDEO-ENABLE-CONTRACT.md` for the exact hardware prerequisites and lifecycle.

The diagnostic Linux, U-Boot and SPL DTBs all **omit video-enable-gpios**. There is no automatic output-enable service. Early U-Boot explicitly applies request-pad mux/input-receiver/pull-up settings; this does not force GPIO bank direction or prove reset/ROM/warm-reset state. The hardware SW/HW request split and actual filtered-rail interlock remain unimplemented and unqualified. Do not add the optional property to the current historical shared-net candidate.

The real kernel compiles the hooks and cancellation calls into the tilcdc objects. A harness extracts the exact patched C functions, compiles them with fault-injecting API stubs and passes20 cases. It also rejects three compiled semantic mutations: wrong polarity, wrong enable value and cancellation after cleanup. This validates software ordering and logical intent, not physical GPIO behavior, true concurrency or power sequencing.

A separate real-verifier negative control injects an enable property into a copied Linux DTB. The verifier exits1 on the explicit diagnostic-property guard and the FAT/DTB mismatch; the original successful DTB remains unchanged. `check-optin-dtb-negative.py` reproduces this test in an isolated tree and does not boot or flash hardware.

The retained compressed image is `ADV7513-VGA-OE-OPTIN-ABSENT-DIAGNOSTIC.img.xz`:

- 6,317,708 bytes, SHA-256 `b66c6cedc33df0daddad980354c936bd73c9b4c00e0e3cad5690c616261ef12f`.
- Independent decompression:202,375,168 bytes, SHA-256 `a3401072d783fc9a2c4d88d1f582c6f09434653ef5928d377450f75128550be1`, matching the verified raw image.

`image-receipt.json` binds the image, source archive/compiler identities and compiled source hashes. `bsp-validation.json`, `lifecycle-result.json`, build/negative logs and invocation receipts preserve actual results. The first build attempt stopped on an empty LD_LIBRARY_PATH component before compilation; the wrapper was corrected and resumed without repeating successful directory-clean steps. Both attempts are retained. The passing entrypoint took459.39 seconds. No build trees, raw202MB image, private keys or credentials are republished. The existing engineering console account remains default-empty; this is not a production account configuration.

Buildroot's bit-reproducible option remains off; identical binary bytes across rebuilds are not claimed. The pinned inputs and executable build/verification procedure are preserved. Rebuild on a host with normal Buildroot prerequisites using `JOBS=2 ./software/am3354-cm4-adv7513-vga/build.sh /absolute/new-build-work`. When reusing a cache after patch changes, clean/repatch both Linux and U-Boot first; the exact commands are in the invocation receipts. Avoid empty library-path entries.

The124 checks do not constitute hardware boot, DDR PHY calibration, measured PCLK, HDMI qualification, thermal/Ceff validation, assembly approval or a common-revision board release. Full native routing, power/control guarantees, CAM and factory files remain separate gates. Manufacturing HOLD remains.
