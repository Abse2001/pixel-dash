# Incomplete TOP AVC projection, not promoted

v46 SHA `2313b69d38fb1d6b4c27abb1f7e63547a96b0afcb4192247eb0d480312783788` is a separate incomplete projection from stablev45. It does not include the later G17 source ECO. Original957df and stablev45 remain distinct.

The83-ball package moves BOTTOM(-17.6,−13.5)R0→TOP(-16,−15.5)R90. Transform is explicitly R90*unmirrorX(oldBOTTOM); A1 becomes(-20.225,−17.125). Every pin is checked against the canonical.65mm14×6minusG3 grid; source ports, radius.125mm Cu, mask, rounded paste and owner IDs move together. Pin1 display metadata is leftside_bottom. All source rows and every existing trace/via/pour record are unchanged. No sibling pour deltas or drill deletions are applied.

Actual schema passes. The actual new-pad/copper screen finds exactly five foreign-via conflicts and no other new AVC pad findings. A separate analytic hole-to-land .2mm check identifies the same five vias:813/817/826/870/935. They remain present and require independently reviewed actual rerouting. SYSBOOT5via870 belongs to the main U1.T2/R_SYSBOOT5 group; it is not an orphan.

All-layer projected DDR_*/VDDS_DDR pad/trace/vialand distances are3.755017mm minimum to the83new lands and2.823292mm to the10.1×4.6mm primary body envelope, above the.5mm guard. DDR planes are unchanged. This projection guard does not qualify return paths or new via locations.

Standalone current r3 body result:11findings/18unknowns/zero axis failures; no AVC body finding remains (v45had12). However, actual current copper has151contacts and GND groups worsen73→78. This is expressly NOT accepted over stablev45. Ground balls must be reconnected along with safe foreign-drill repairs. Actual source entrypoint still rejects165failures/55unplaced sources, no artwork. New TOP mask/paste/land projection requires independent review and actual CAM verification; prior BOTTOM coupon acceptance cannot silently transfer.

Producer `flip-avc-top-projection.py` and compact delta reproduce the input exactly from immutable957df. Parent is performing read-only finite via relocation searches; this worker owns subsequent actual native edits and regression replay.
