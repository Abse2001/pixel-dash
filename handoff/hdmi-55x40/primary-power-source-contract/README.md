# PRIMARY AUX300-3V3 power source contract — 95 owners

This is the single source/ownership plan for the authorized PRIMARY ADV candidate: **internal-only TPS62913 RAW, dedicated LT3041 carrier, LT3045 quiet1.820V star and eight-channel hardware PG/OE**. Existing GPIO feed, CPU G17/reset and PG3→RUN_PG stay as stable49/v50. It supersedes old raw restoration, TPS62824 precise-stage and retired carrier1.8/PG1/dump instructions for this profile. GPIO-feed, RTC-reset and newer ADV3 RC alternatives remain separate and unadopted. L_ADV_3 is a held existing owner, not an implicitly qualified XGL/RC substitution.

The bound input is stablev50 SHA**0fa3a2baf4b42e91e3c89d20781a40e35b84653e8091c593e67bbf8781bd6609**. Frozen input bytes and hashes are included locally; this producer does not invoke old workspace-only AUX helpers. `build-contract.py` emits full retained-plus-new source intent, one canonical power-net namespace, and the95-part placement proposal. `ownership-contract.json` binds **35 current native owners once**,54 retained-port changes,20 exact-MPN assignments, three unit-only inductor normalizations and source-trace rebindings. The15 already-retired1.8 owners are verified absent and are not deleted again. Sourceboard/project/internal-connection records remain present. An unused legacy singleton metadata ID and ferrite annotations unsupported by the SDK are preserved in explicit sidecars; no fictitious10µH ferrite is emitted.

| Routing cohort | New owners | Current design |
|---|---:|---|
| AUX_CARRIER | 28 | Isolated5V input/eFuse, LT3041, TPS2553 and reviewed carrier block |
| RAW_INTERNAL | 11 | TPS62913RPUR3.296V, four22µF outputs, internal loads only |
| QUIET_STAR_PG | 56 | LT3045 quiet-star, AUP default-disable, TMUX and eight monitors |

All95 names/IN/OUT/ILIM/SET/pullup roles are unique. HardwareOE10k RAW pullup, software-disable2.2k GPIO pullup and PG10k RAW pullup have distinct roles. The bleeder is before the carrier limiter; OUTS is a separate Kelvin port. RAW enable follows **PMIC VDD3V3→R_GPIO_3V3→GPIO_IO**, while RAW does not supply GPIO_IO. The host drives a private SW disable net, never hardwareOE directly. The carrier profile guarantees no measured result here: its planning allocation remains200mA external+16mA internal, with300mA ceiling rather than300mA usable. Eight original carrier input/1.8 pins stay individually isolated; contact bounds do not assume equal sharing.

`source-proof.json` records actual negative controls rejecting parallel ILIM, self-enable and wrong native inputs. Both pinned SDK schemas retain every emitted field in the **1340-record combined fragment** and **3506-record source intent**. `raw-cap-ledger.json` inventories eleven RAW-connected capacitors:108.5µF nominal,139.5525µF tolerance/temperature upper screen, required total≤200µF and local Ceff≥40µF. `load-ledger.json` derives current allocations from the combined graph: RAW steady0.340A, simultaneous planning peak0.571586A, quiet-LDO startup0.373059A against0.375A interface. Unallocated reserve replaces stale retired-discharge accounting. These are engineering allocations, not guaranteed receiver/dynamic maxima or a new DC solve. The six carrier-LDO input capacitors are on VIN5, not RAW.

`apply-to-candidate.py` is the exact application producer. **Default is dry run**, and no native was written by this worker. It checks source/fragment/ownership hashes, proof status, all source rows and each owned native record. It removes only enumerated old component-owned footprint/courtyard/CAD metadata, replaces SOURCE rows with the full intent and adds95 proposed footprints. It preserves every original trace, via, pour, hole and CPU/DDR physical record. It neither recolors whole nets nor deletes dangling copper automatically. Source-equivalent rebinding to a later SI native requires an explicit new SHA and identical whole-SOURCE signature plus all35 owned-record hashes. Applying twice fails those guards.

```sh
python3 build-contract.py /path/to/stable-v50.circuit.json.gz
python3 check-contract.py /path/to/stable-v50.circuit.json.gz
python3 build-ledgers.py
python3 apply-to-candidate.py /path/to/stable-v50.circuit.json.gz
```

SI alone may request a concrete isolated output:

```sh
python3 apply-to-candidate.py /path/to/native.circuit.json.gz \
  --expected-input-sha256 EXPLICIT_VERIFIED_SHA \
  --output /existing/separate/integration/native-floorplan.circuit.json.gz
```

The dry run predicts candidate SHA**428e01282bfbc8c77e0eebbf74d907ff6f892470193a09aa2cb5adf603f37d51**,13075 records and49 retained unplaced parts. This is an **incomplete engineering candidate**, not an approved layout. The frozen95 fragment has zero local pad/body failures; actualv50 projection still has**387 copper conflicts,94 drill conflicts and one retained-body collision (carrierLDO/REXT)**. It has zero projected DDR/edge hits, no unknown retained bodies and one unknown custom-harness body. The reviewed A0 pose isBOTTOM(13.4,−11.25); f077 source input remains archived unchanged. All positions remain held until SI's actual native routing/DRC checks. Metadata-equivalent old1.8-domain net renames and GPIO/OE splits are listed separately; do not silence those conflicts by arbitrary relabeling or removing GND barrels.

`held-backlog.json` gives cohort order and exact unresolved work. Body/height facts are exact-MPN selected facts, not procurement availability or underside-fit approval. The custom20AWG termination, joined85-land LT3041 OUT/cap mask/paste, new courtyards/CAD/CPL, raw Ceff/ESR/ESL, thermal paths, normal/fault sequencing, reference-noise and actual receiver loads remain held. PMIC GPIO full-load voltage/thermal remains conditional. CPU D-grade90°C junction, AUP85°C and retained X5R85°C limits prevent any blanket125°C or85°C-ambient board claim. The user did not specify an ambient rating.

Existing124-check BSP and engineering image are preserved without a redundant rebuild. After power adoption, nominal DTS supply descriptors (including1.820V star) and actual verify/compression entrypoints need rebinding; DTS values are not electrical guarantees. Mounted rail/PG/OE/startup/shutdown/brownout, DDR boot stress, HDMI/clock waveforms, receiver pin evidence, calibrated thermal/ambient uncertainty and manufacturing reviews remain open. **Manufacturing HOLD. No publication, order or hardware approval is performed by this packet.**

The final eight-channel endpoint manifest is `eight-monitor-bindings.json`. It rejects the archived V17 software-control hint and selects actualCPU **U1.N5/source_port_84**, one of the independently verified nineVDDSHV6 supply balls, forGPIO sensing. All retained PCBport/pad IDs, full-row hashes and coordinates derive from actualv50. DVDD physicaltap isADVpin51, with allfourDVDD supplypoints inventoried; AVDD/PLL/westVCCB remain distinct remote-sense requirements despite sharingSTAR. VIN includes actualU_LS.pin1 supplyanchor plus the proposednewPGmonitorVCC tap; that routing is not installed. No remoteKelvin, bankdrop or mounted capture pass is implied. Run `build-monitor-bindings.py NATIVE` before `check-contract.py` after regeneration. Rebinding source-equivalent95 onto a later native preserves unrelatedphysicalgeometry but requires fresh endpointcoordinates before routing; v50 coordinates are not a claim about a later TOPAVC revision.
