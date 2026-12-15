# Original MS7210 — exact C24 binding and mounted readiness

This follow-up keeps the original recovered957 board active. It changes no
native, source circuit, software, fitted population or manufacturing decision.
The independent power/BSP review remains applicable. ADV/TMUX work is parked.

## What was reproduced

`rebind-c24-readonly.py` reads the pinned957 gzip and the pinned original
`prepare-pclk-assembly.py` functions. In memory, it reproduces the complete
stock fitted1.8V850e9f8c… and3.3V5f0dbdcc… hashes before changing only
C_SYSBOOT13_DAMP from27pF/Fenghua0402CG270J500NT to the proposed
24pF/Fenghua0402CG240J500NT. All physical/CAD records remain identical;
reverting that one source record restores the exact stock hashes. No native
file is emitted. A second replay is byte-identical, and a wrong-native digest
negative control rejects before creating its output report.

Proposed C24 hashes, **not adopted**:

| Fit | Proposed in-memory native SHA256 |
|---|---|
|1.8V|f3947638ed1e289ed0e4690e293151b50d610d0b32531fd3c025689c97f45089|
|3.3V|aca8c5e8fe0b62d1c03adfdbc0f88e9ec014839ac82bca54cc0dfc45b5de945a|

This fixes an evidence-binding gap, not the transient model. The archived
C24 assembly replay actually names native138766153574ef7a36b52b12600556353b05233cfd8835d6f6ee6189cccff4ae;
its stock and candidate hashes differ from these957 fits. That alone does
not prove copper differed, but no exact equivalence receipt was recovered.
The historical selected eight-anchor timing diagnostics must retain their
historical geometry/model scope until equivalence or an exact957 replay is
established. The new receipt proves source/physical identity only. Capacitors
are open in the inspected static solver, so this substitution does not change
that DC model; it is not a new numerical transient/receiver pass.

## Public C24 component evidence advanced

The exact [C285039 listing](https://item.szlcsc.com/270464.html) links a
manufacturer-authored Fenghua GENERAL TYPE MLCC document. Its unsigned
[public PDF URL](https://atta.szlcsc.com/upload/public/pdf/source/20260730/02F3503A6D76391150EDFB346112EFA5.pdf)
was retrieved successfully:3,187,974bytes, SHA256
705023d3be0454148a96fc2715d249a32d8ff442e70b64d1116d3490ed1d8136.
The previous local fetch barrier is therefore resolved for this family
document. Its ordering, dimension and reflow pages were visually inspected;
structured facts and exact957 pad rows are in
`c24-public-family-and-land-review.json`. No signed URL/query is archived.

The ordering rules support24pF/±5%/50V/C0G/nickel-barrier/reel, and the family
states C0G±30ppm/K over−55..125°C. The document is a general family sheet;
24pF itself is absent from its standard-value range table and its cover
revision/date/customer fields are blank. Do not promote its neighboring
22/27pF CA thickness entry into an exact24pF approval. The conservative0402
family body envelope is1.20×.70mm/height.70mm, pending an exact size record.

At the actual270° placement, C13's long axis is Y. Its inner gap is.3400044mm,
each pad length along the part is.499999mm, transverse width.540004mm.
The CA recommended row accepts the gap/width but specifies pad length
.35..45mm. The wider CB/CC row accepts length/width but specifies gap
.40..60mm. Thus the existing pattern is not wholly inside either recommended
row. This is an inherited stock27pF/proposed24pF process-review deviation,
not a demonstrated solder failure or automatic instruction to resize/reroute.
Exact size and assembly-process acceptance remain separate from electrical
timing. No arbitrary tolerance or footprint approval was invented.

## Thermal and software boundaries

The original thermal entry point was replayed against the hash-bound loaded
1.8V DC receipt. It exactly reproduces129.140211707°C at the preserved
85°C/100.2°C-per-W JEDEC screen, margin−4.140211707°C to125°C.
`thermal-arithmetic-replay.json` explicitly keeps physicalEvidencePassed=false.
The1mA ground-current allowance and mounted thermal path are unverified;
85°C is a harsh screen, not a user-specified board ambient rating. This
loaded1.8V result does not describe the default3.3V selector fit. No regulator
architecture or device change is made.

The existing `bsp-readonly-revalidation.json` verifies all15 canonical MS103
software inputs and compressed/raw image bytes. No software changed in this
follow-up, so a duplicate build is unnecessary. MS103 is an engineering image,
not a hardware boot/DDR-calibration result. In particular, normal Linux runs
S60ms7210 and releases/programs the transmitter automatically; this is not an
image promising disabled video. The bring-up plan records that sequencing
constraint instead of silently substituting the parked ADV image.

An additional attempt to run the actual unchanged103-check verifier through
a read-only symlink shadow of the historical `hdmi-release-build/output`
fails immediately: its required `build/linux-6.12.117` directory is absent
after build-tree cleanup. The failed attempt is preserved in
`ms103-actual-verifier-replay.{json,log}`; it is not a fresh103-pass receipt
or an image mismatch. Retained source/image hashes still match the completed
MS103 receipt. No ADV build-source substitution or duplicate build was made.

## Mounted test readiness

`ORIGINAL-BRINGUP-PLAN.md` gives the original-fit sequence, actual pin51/pin52/
EP coordinates, original UART mapping, image/reset behavior, rail/load/thermal
checks and same-revision evidence requirements. Both `mounted-*-NOT-MEASURED`
templates bind the exact stock fitted hashes and MS103 image, and deliberately
leave board serial, receiver limits and measured capture records empty.
Both correctly fail the existing strict readiness checker; the current
`mounted-template-checks.json` records that result. They are templates, not
physical evidence or claims that both voltage fits were tested.

The public MS7210 source still lacks numerical guaranteed pin51 VIH/VIL,
input admittance and powered/unpowered clamp-current limits. Its timing table
is simulation-derived. A mounted characterization basis and accepted limits
must be explicit; missing public data does not authorize wholesale redesign.
Production release still needs the selected assembly's measured PCLK/data,
rail/reset/return behavior, thermal envelope, physical boot/DDR and HDMI
evidence. Historical TX2−44.76dB energy convergence stays accepted for that
metric, without a fabricated5dB waiver for unrelated electrical limits.

**Manufacturing HOLD.** This packet supplies exact identities, reproducible
read-only checks and an actionable test sequence; it supplies no bench pass.
