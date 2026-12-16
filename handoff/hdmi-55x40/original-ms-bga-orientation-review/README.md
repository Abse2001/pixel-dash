# Original4f CPU and TwinDie BGA orientation audit

The actual420source-port/PCB-port/land positions agree with the manufacturer ball-grid geometry and the declared TOP placements. No mirror, missing-ball, A1-corner or package-family error was found. This read-only sidecar does not change native pads, source, CPL, firmware or chips and does not establish the factory library's placement zero-angle.

| Part | Exact package basis | Actual TOP placement | Actual A1 |
|---|---|---|---|
| U1 AM3354BZCZD80 | ZCZ324,0.8mm,15mm class | center(5.4,−1.85),nativeR0 | NW,(-1.400088,4.950088) |
| U_DDR MT41K512M16VRP-107 IT:P | Exact96ball8×14mm VRP/SACQ TwinDie,0.8mm | center(−19.8,−1.85),nativeR270 | NE,(-13.800012,1.349892) |

[CPU actual-top atlas](U1-top-atlas.svg) · [TwinDie actual-top atlas](U_DDR-top-atlas.svg). Hover balls for their primary function and actual pad ID. These are schematic inspection drawings generated from actual4f coordinates, not photographs or approved factory assembly pictures.

The CPU has18×18balls with letters A–V excluding I/O/Q/S. The TI package outline p260 shows top-body A1 at the northwest corner and the opposite-view grid with A1 southwest. Native CPU number increase→east and letter increase→south is consistent with that view change. The separate TI ZCZ TOP pin-map tables pp15–17 draw letter columns east and number rows north; a rigid90°reference rotation brings that table to the native frame. A differently oriented printed TOP table must not be mistaken for a mirror or copied as a factory zero-angle. All324centers match the expected0.8mm lattice to<0.0002mm (source conversion/rounding), and each source-linked PCB port equals its actual land center.

The exact Micron TwinDie Figure2 p5 is explicitly TOP: rows A–T excluding I/O/Q/S, columns1/2/3/7/8/9 only. Figure3 p8 shows the opposite-view mechanical grid with columns9→1. The audit uses the TOP ball map, then the actual270°rotation, yielding A1 northeast and the14×8mm body axis on this board. All96centers and source-linked lands match. VRP identifies the exact SACQ package; it is not inferred from a generic monolithic4Gb x16 ballout.

## Functional ball audit and inherited low-byte permutation

The audit independently parses52DDR-related ZCZ ball functions from TI Table4-2's **second ball column** and compares the stored AM3354 map. The complete96ball Micron TOP role table is preserved in the checker. Address/control including A15=M7, CS#=L2, CK/CK#, both DQS pairs, masks, VDD/VDDQ, VSS/VSSQ, VREFDQ/VREFCA, ZQ and NC assignments are bound to actual source connectivity keys. VDD/VDDQ match the CPU VDDS_DDR domain; both VREFs match DDR_VREF. This is electrical net ownership, not analog margin or solder-quality evidence.

There is one explicit inherited deviation from literal same-index DQ naming: DRAM F8/DQ3→CPU P4/DDR_D7 and DRAM H7/DQ7→CPU N2/DDR_D3. The other94RAM role/index checks match literally. `inherited-swap-routing.json` proves these endpoints already appear in the preserved routing input's connections16/20; they were not introduced by this audit. No source comment claiming an intentional swap was found, so “documented prior intent” is not invented.

Both exchanged bits remain in lowerDQ[7:0] with the same LDQS/LDQS#/LDM group, and DQ0 remains fixed. The mapping is a bijection: all65536word patterns round-trip under the same write/read permutation, and byte-mask membership is preserved. That explains why the pair is not by itself a demonstrated normal-memory functional mismatch or package mirror. General manufacturer DDR3L guidance describes within-byte bit permutations; this is not presented as AM3354-specific written approval. A subsequent TI-family primary follow-up below now provides explicit within-byte guidance; no board-specific timing guarantee follows. Actual PHY/training behavior and boot/walking/masked-write tests remain hardware checks. There is no evidence here justifying a speculative copper/firmware swap to erase the observed inherited mapping.

This audit does not claim DDR setup/hold, source-impedance calibration, MPR/write-leveling qualification, hardware boot, x-ray joints, stencil/ball capture or factory library zero-angle acceptance. Actual CPL rows are preserved unchanged in `actual-cpl-rows.json`; machine-specific top orientation and pin1 mark still require assembly review against this physical ball atlas. Existing107software/static DDR evidence retains its separate stated scope.

Primary PDFs, pages and digests are in `primary-provenance.json`. The exact Micron p5 map and TI p260 package drawing were visually inspected during this review. `check.py` replays the420coordinate checks,52TI role checks,96RAM audit including the2explicit swaps and exhaustive permutation test from the named frozen local inputs. No EM, compiler or native writing is invoked.

## TI-family primary follow-up and model labels

TI-hosted TIDU832B p17 §2.3.1.2.5 explicitly permits data-bit swaps within a byte lane in its AM3359 DDR3 reference-design discussion. Its document/hash is preserved in `ti-swizzle-primary.json`; this supersedes the earlier finite “no TI source retrieved yet” status. It does not transfer the reference design’s different termination/topology or measured performance to this board. The actual3↔7permutation stays in the same lower byte, with DQS/DM unchanged.

Applicable Micron4Gb-x8 base p127 describes write-level feedback on primeDQ0; p147 MPR permits prime-only output or allDQoutput. In the TwinDie package the two x8primeoutputs correspond to externalDQ0 andDQ8. Both are unchanged, so this swap does not redirect those prime feedback bits. TI TRM DDR3initialization p921–922 writesMR3=0 (normal array/noMPR) andMR1bit7=0; actualcompiledMR1=4 agrees. This is initial configuration evidence, not a claim of hardware training execution. Later MPR/write-leveling diagnostics must still follow primary timing/ODT/entry/exit requirements; no automatic functional test result is inferred.

`model-endpoint-map.json` binds all50existing controller-named analytical routes to the actual CPUball/function and physical Micronball/function. Thus controllerDDR_D3 means CPU N2→MicronH7/DQ7, while controllerDDR_D7 means CPU P4→MicronF8/DQ3. The existing route labels are controller signal names, not assertions that DRAM bit numbers are identical. All captured route geometry and model math stay unchanged; the previously stated whole-ballDQcapacitance bounds cover either physical pin. No new analog, timing or calibration pass is claimed by this labeling correction.

The [independent recovery peer](recovery-peer.json) freshly derives all52ZCZ DDR roles from the pinned TI PDF, reproduces every field of the420-center/96-role report in a separate output directory, and binds all50model route endpoints to actual source cohorts and physical Micron functions. A wrong physical RAM endpoint is rejected. TI p17 within-byte guidance and the exact TwinDie TOP map were visually checked; Micron p127/p147 prime-DQ constraints were read from the pinned primary. This does not expand the check to every non-DDR CPU function, hardware training, analog margin or factory zero-angle approval.
