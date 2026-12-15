# HDMI 55 × 40 mm engineering transfer

**Manufacturing hold.** HDMI compliance, mounted clock and regulator verification, and the final boot-image rebuild remain open. The TX2 receipt records a diagnostic run.

From this directory, reconstruct and verify the exact compressed delta before applying it.

```sh
cat layout-delta-parts/part-* > layout-zero-clearance.engineering-delta.json.gz
printf '%s  %s\n' 905ce8281af90c8b2f510eda5e6ef28961120197d4a6c3c56dcbfb783fbb0825 layout-zero-clearance.engineering-delta.json.gz | sha256sum -c -
```
