# Original MS7210 simulation integration

The corrected outward-contact AIR standards replace an earlier fixture that unintentionally bypassed part of the nominal resistor. Native PEC-network readback found a 90-ohm load and approximately 93.2-ohm source where the old XML labels said 100 ohms. The corrected fixed interfaces read approximately 100 ohms without that bypass. Preserved old readbacks are diagnostic history, not a current calibration pass.

The completed 25/100/400-ohm standards and independent 200-ohm holdout support the explicitly stated AIR-fixture error bounds. That correction has not been applied as full-board de-embedding and does not supply physical MS7210 source, receiver, cable or material guarantees. The actual035 operator topology and copper-projection checks are useful preparation. The 1000-step board run demonstrates execution/performance; it is not a completed settled full-path HDMI qualification.

The longer transient was still active when these completed packets were integrated. No unfinished output is represented here as complete. The accepted historical -44.76 dB global-energy residual remains a separately scoped user acceptance, not insertion loss or a blanket specification tolerance. A paste-only derivative can share the explicitly proven identical conductor/source model; final native identification and evidence association must still name both revisions.

Integration verified all124 entries of `artifact-hashes.json` after the corrected-contact and operator packets. No solver or physical board was changed by integration.
