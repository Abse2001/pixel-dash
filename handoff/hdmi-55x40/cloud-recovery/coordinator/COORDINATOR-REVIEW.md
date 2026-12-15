# HDMI recovery integration review

Manufacturing hold. Three native independent workers were launched concurrently in separate directories: recovery/GitHub, HDMI SI, and mounted-PCLK/regulator/BSP release checks. This review does not authorize manufacturing, merge, or publication of another prototype.

The pinned baseline is `8f68e73f381c631ee3cd705da96f59867f87c9e4`. `audit_handoff.py` reads the full main handoff and HDMI README, hashes their bytes and all twelve compressed HDMI handoff archives, and inventories Markdown reference availability. Run it with `python3 audit_handoff.py REPOSITORY OUTPUT_DIRECTORY`. The result is `handoff-integrity.json`.

At the pinned checkout, the main handoff contains 530 unique old-workspace paths, none present in this fresh environment. This does not mean all underlying evidence was lost: the checked-in recovered TMDS archives preserve selected captures under portable repository paths. Consult the SI archive audit rather than interpreting old absolute links as available files. The README has one missing repository-relative target: `layout-zero-clearance.engineering-delta.json.gz`.

The documented replay entry point was attempted with the pinned `layout-118.circuit.json.gz`, the documented engineering delta path, and a new output path. It exited 1 with `FileNotFoundError` for the engineering delta, before creating any candidate output. Thus no current-board connectivity, CAM, DC, DDR or electrical regression can be claimed as newly reproduced here. The expected exact candidate hash remains `957df71c175f9c67d2dd97b512df4e80b8bfc953c6a9f40359ce383131d4fbd8`; expected compressed delta hash is `905ce8281af90c8b2f510eda5e6ef28961120197d4a6c3c56dcbfb783fbb0825`.

Recovery of `HDMI-55x40-recovery.bundle`, or the exact verified delta from it, is required to advance current-board geometry conclusions. Keep recovered source, archived receipts and fresh reanalysis distinct. Historical 206-net / zero-short / zero-clearance claims remain scoped to the inaccessible exact candidate. The archived 118-site circuit and older hosted prototype are identified as older revisions throughout this handoff.
