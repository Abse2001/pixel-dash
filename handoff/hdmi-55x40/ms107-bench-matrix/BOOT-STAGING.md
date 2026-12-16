# Planned pre-Linux bench staging

The retained MS107 image automatically starts the display and `S60ms7210` after Linux boots. The actual retained U-Boot configuration selects a three-second, non-keyed autoboot countdown and an interactive command line; [the source binding](boot-staging-source-binding.json) matches the actual build receipt. These configuration facts are not an observed UART session or a hardware interlock.

For the later bench session, apply the [objective bench matrix](README.md) and its assembly/current-limited-source requirements. Capture UART from power-on. Interrupt U-Boot during its countdown and confirm an interactive prompt before relying on this staging point. At the prompt, read and save:

```text
version
printenv bootdelay bootcmd
```

Remain at that prompt while recording the applicable rail, current, reset and temperature observations. This prevents automatic Linux/MS initialization at this stage; SPL has already programmed supplies and initialized/tested DDR. It is not a ROM-only power test and does not establish that the transmitter is physically held in reset. Measure actual reset/clock states rather than inferring them from the console. If interruption or the prompt was not observed, the paused state is unproven.

After the bench operator has checked the relevant limits and attached the required probes, `run bootcmd` continues the existing boot path. Keep the complete UART and MS-init logs, image/card identity and measured clock/rail records. No `saveenv`, flash write or new firmware profile is needed for this planned staging procedure. It has not been executed on hardware here.

For steady active video, use the [existing guarded clock-register capture](../ms-clock-polarity/ON-TARGET-CLOCK-READBACK.md), then measure PCLK/data/return at the fitted MS7210. A correct register mask proves programming only. The initialization's internal sampling selection and receiver/die-return limits remain unresolved; unexpected timing calls for measured configuration review before copper changes.

The [underside height and access review](../original-ms-bottom-height-closure/README.md) distinguishes four landless routing anchors from physical probe contacts. A `TP` name alone does not establish an accessible test pad; actual same-net land candidates still need access/probe-loading qualification.

The [EMIF timing review](../ms107-emif-timing/README.md) also limits temperature claims: 95°C is the fitted DDR package's case limit, not an established operating envelope for this image. SRT/ASR are clear and extended-temperature self-refresh is unqualified. No whole-board ambient rating, physical boot, timing, thermal or manufacturing approval follows from this procedure.
