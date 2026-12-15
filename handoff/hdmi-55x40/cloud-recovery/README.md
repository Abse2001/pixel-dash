# Historical fresh-cloud recovery checkpoint

**Superseded recovery blocker:** the exact delta/native geometry is now recovered and verified. See [active exact-recovery status](../exact-recovery/README.md). Earlier absent/pending statements below document the pre-transfer search phase; they are not current blockers. Software build completed with102passing static checks, not hardware qualification.

# Fresh-cloud HDMI recovery checkpoint

**New original-task route:** the bundle is visible in the original task file viewer, with a pending final-transfer approval and no verified download. See [transfer status](ORIGINAL-TASK-TRANSFER-STATUS.md). Prior missing/unavailable statements apply to this fresh environment.
See the [exact evidence and resume plan](NEXT-REQUIRED-EVIDENCE.md) for the remaining external blockers and acceptance gates.

Manufacturing hold remains in force. This checkpoint preserves the accessible HDMI engineering inputs and independent replay evidence. It does not reconstruct or release the missing latest board.

The source is `8f68e73f381c631ee3cd705da96f59867f87c9e4` on `am3354-cm4-hdmi-recovered`. The destination is the existing public `Abse2001/pixel-dash` repository, on a dedicated non-default branch. The older hosted tscircuit prototype is not the latest geometry.

## Exact geometry recovery

The 118-site native snapshot, editable project sources, delta replay utility, zero-clearance verification report, PCLK/BSP evidence archives, TMDS raw capture archives, calibration ledger and manifests are available in the baseline. `recovered-assets.json` records file hashes. The native 118-site snapshot decompresses to SHA-256 `7a6b0ad2826a9003a0c292847b4cc77396616909fc3547a544e917f00fbb568b`.

The exact latest delta and `HDMI-55x40-recovery.bundle` were not recovered. The README links a delta absent from its own tree. All fetched remote histories lack that path. The documented bundle-only commit `b9d656d2298ff0a07223140f9db91c33b20f29b1` is absent locally and origin rejects its fetch as `not our ref`. The 55x40 branch at `084eb88639af40c03ab215916f1cbe2e0b109105` provides a recovery narrative, not those bytes. Accessible workspace, visible message history and Library searches found no exact bundle transfer.

To finish recovery, obtain the original bundle or exact compressed delta through an authorized file transfer. Verify a bundle with `git bundle verify`, inspect its heads, and verify the delta SHA-256 `905ce8281af90c8b2f510eda5e6ef28961120197d4a6c3c56dcbfb783fbb0825` before replay. Use the command in the parent README; require resulting native SHA-256 `957df71c175f9c67d2dd97b512df4e80b8bfc953c6a9f40359ce383131d4fbd8`. Inspect changed files for credentials and unrelated history before publishing. Do not silently use the 118-site snapshot for current-board claims.

## Release conditions

The reported 206-net, zero-short and zero-clearance latest-layout results remain historical claims tied to unavailable exact geometry. Existing TMDS captures may support isolated fixture and waveform analysis only after their own provenance checks. Calibrated full-path HDMI, mounted receiver pin-51/PCLK limits and measurements, regulator thermal/load-transient validation, and matching final boot-image rebuild remain open. No order, ready marking, merge or new-audience publication is authorized by this checkpoint.
