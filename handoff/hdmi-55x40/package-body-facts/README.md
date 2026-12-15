# Reviewed TI body/height facts — no assembly approval

`reviewed-package-facts.json` provides14 exact manufacturer-code mappings across four package drawings, each tied to a primary PDF URL, SHA256 and page. It covers requested TLV75512/18/33 PDRVR/PDBVR, LVC1G07 DBVR/DCKR, LVC1G04 DCKR, TPS3808 G01/G18/G33 DBVR, TPS22918 DBVR and TLV62569 DBVR. This is dimensional evidence, not stock, pin-function, mounted-clearance or manufacturing approval.

The canonical TOP reference has leads left/right and pin1 upper-left; Y runs along the three-pin lead row. DBV5/DBV6 bare molded-body maximum is1.75mm X×3.05mm Y, seated height1.45mm. **Current primary DBV notes exclude up to0.25mm mold flash/protrusion per side.** A conservative plan body envelope is therefore2.25×3.55mm. DCK5 similarly has bare1.40×2.15mm and1.10mm maximum seated height, with the same0.25mm/side exclusion: conservative plan1.90×2.65mm. These are body dimensions, not3.0/2.4mm lead spans or larger PCB land extents.

DRV6 WSON is2.10×2.10mm, maximum seated height0.80mm. The cited DRV drawing has no equivalent body flash-exclusion note, so DBV/DCK's added0.25mm is not transferred to it. Its exposed thermal pad is an additional land, not an external-body enlargement.

`bind-instance-axes.py` independently binds native pin1/pin3 land centers to the canonical lead row, verifies their1.9mm DBV or1.3mm DCK pitch, and checks native rotation against the observed row. At90° DBV flash-inclusive body becomes3.55×2.25mm, not2.25×3.55mm. Bottom mirroring does not change these axis lengths at cardinal rotations. DRV is square. Both archived fitted3.3 and1.8 native hashes produce12 exact-code instances and one explicitly conditional unsupported ordering alias; all applicable lead-row checks pass. No clearances were tested by this utility.

`TPS3808G01DBVR-TP` is **not** promoted to an exact TI orderable code. The receipt names TPS3808G01DBVR only as a possible base mechanical family, with exact ordering verification false. Resolve the original supplier/manufacturer identity separately. Nothing here silently validates the suffix or fitted component.

Use the flash-inclusive bounds for a conservative worst-body screen, retaining bare bounds as provenance. Do not infer underside clearance from1.45mm or1.10mm maximum package height versus a nominal1.5mm mating dimension: board/connector/assembly tolerances and local obstruction require the actual mechanical contract. No underside qualification is claimed.

Example replay:

```sh
python handoff/hdmi-55x40/package-body-facts/bind-instance-axes.py /workspace/hdmi-fitted-generated/fitted-3.3.json.gz --expected-sha256 5f0dbdccd268ae7019fff969cc395c500adc8f9d9bc7bdc8e57471a0b83cc53e --out /tmp/fitted-body-axes.json
```

Negative controls detect a90° axis swap, treating bare DBV size as flash-inclusive, promotion of the unsupported suffix and inferring a nominal underside clearance approval. Recovery remains the sole manufacturing/export writer; this packet changes no native geometry or manufacturing fields.
