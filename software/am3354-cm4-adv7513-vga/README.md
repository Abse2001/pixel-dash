# ADV7513 isolated-VGA diagnostic firmware variant

This separately named Buildroot external tree targets the incomplete ADV7513/AVC24 hardware redesign. It must not be flashed as an MS7210 image. The original MS7210 external tree remains at `../am3354-cm4`.

Build with `JOBS=2 ./software/am3354-cm4-adv7513-vga/build.sh /absolute/build-directory` from repository root, using normal Buildroot host prerequisites. The bounded wrapper and qualification limits are in `handoff/hdmi-55x40/adv7513-bsp/README.md`.

The variant restricts the physical LCD bus to RGB565, caps Linux modes at25.175MHz, selects the ADV7513 bridge/connector drivers and explicitly selects opposite launch/capture clock edges. GPIO1_27 is an input with pull-up, named ADV_VIDEO_OE_N. The old MS7210 startup binary/service is absent. No service automatically enables video. Hardware startup/power-good/brownout interlock is still required; a software-only GPIO toggle is not accepted as that guarantee.

The static verifier checks compiled sources, drivers, DTBs and actual on-image files. A successful build is not a hardware boot, DDR PHY calibration, working HDMI output or manufacturing approval. The hardware candidate's native placement/routing, full-temperature receiver/load bounds and correlated power checks must be finished before integrating a final image. Do not run the old MS7210 register initialization commands on this variant.

The optional DRM video-request hook is described in `VIDEO-ENABLE-CONTRACT.md`. The diagnostic DTS deliberately omits `video-enable-gpios` in Linux, U-Boot and SPL. Compiling the hook does not enable it. Early U-Boot now explicitly initializes the request pad's mux, receiver and pull-up; that pad table does not establish GPIO bank direction or prove the reset/ROM interval.
