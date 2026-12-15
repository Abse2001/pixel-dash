# Candidate lineage — no silent board replacement

The original exact MS7210 native remains 957df71c… and the original fitted outputs remain 850e9f8c… / 5f0dbdcc…. Their tested 102-check engineering image is preserved and predates the new canonical Linux pixel-clock cap. Current canonical source now caps tilcdc at 74.25 MHz; a fresh matching image is required before claiming current-source BSP validation. Merely reading a U-Boot DT property does not establish a runtime U-Boot clock guard.

The ADV7513 alternative is an incomplete electrical and software contract in adv7513-candidate, with a separate 25.175 MHz VGA DTS and explicit isolation/OE control. The compiled OE input pull-up correction and three-cell AM33xx pinctrl checks are preserved. There is no routed ADV native board, full electrical qualification or passing full BSP image claimed by these documents. The root's separate ADV BSP build remains in progress.

The TPS7A2618 regulator trial is preserved on the same repository's candidate/hdmi55x40-tps7a26-not-adopted branch at commit a936221c1b1437158b7a82013c74e318c227b92f. Its global MPN/power-source edits were deliberately NOT merged or cherry-picked into the active recovery branch. The v2 candidate's actual native DFM and modeled DC passes do not solve its output-discharge behavior regression. The preferred alternative is being developed separately. Original TLV geometry/source lineage is preserved.

These named alternatives are reversible engineering work, not orders, manufacturing approval, new audience publication or a replacement for the existing board without review.
