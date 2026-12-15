# Candidate lineage — no silent board replacement

The original exact MS7210 native remains 957df71c… and the original fitted outputs remain 850e9f8c… / 5f0dbdcc…. Their earlier 102-check engineering image is retained as historical. The current canonical MS7210 image now matches the 74.25 MHz cap and passed 103 static checks; the actual image, entry-point log, source hashes and wrong-cap DTB control are preserved in ../ms7210-cap-replay/. No hardware boot is claimed. Merely reading a U-Boot DT property does not establish a runtime U-Boot clock guard.

The ADV7513 alternative is an incomplete electrical and software contract in adv7513-candidate, with a separate 25.175 MHz VGA DTS and explicit isolation/OE control. The compiled OE input pull-up correction and three-cell AM33xx pinctrl checks are preserved. The separate diagnostic BSP completed a fresh real build and 112 static checks; its image and receipts are preserved in ../adv7513-bsp/. Video stays disabled. This establishes neither a complete routed ADV board nor hardware/electrical qualification.

The TPS7A2618 regulator trial is preserved on the same repository's candidate/hdmi55x40-tps7a26-not-adopted branch at commit a936221c1b1437158b7a82013c74e318c227b92f. Its global MPN/power-source edits were deliberately NOT merged or cherry-picked into the active recovery branch. The v2 candidate's actual native DFM and modeled DC passes do not solve its output-discharge behavior regression. The preferred alternative is being developed separately. Original TLV geometry/source lineage is preserved.

These named alternatives are reversible engineering work, not orders, manufacturing approval, new audience publication or a replacement for the existing board without review.

The incomplete ADV native increment is preserved under ../adv7513-candidate/native-increment/: exact candidate SHA a88455da85cf89ce6e508559c1e20568b0846301faea03e5669ee7d0079a3f17, seven placed of 63 new components, 352 measured new-pad foreign-copper findings. Integration independently reconstructed the compact delta, verified all 154 protected DDR/mechanical records, and reran the 820-record schema and five local ground-route checks. This is an unfinished placement/routing checkpoint, not a connected alternative.

The separate TLV758 lineage is preserved on candidate/hdmi55x40-tlv758-incomplete at 21f85d38f30848881915b1c753252a946f3e12b3. It includes the incomplete power fragment and source-only barrel-model regression packet; neither native adoption nor source-solver adoption into the current recovered board occurred.
