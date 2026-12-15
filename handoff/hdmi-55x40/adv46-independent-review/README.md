# Independent ADV46 source-contract review

The source-only replay against actual PRIMARY62 reproduces the archived contract and 26 exact MPN-only operations, preserving all other records. Both pinned schemas retain all 3,506 source records; six semantic negative controls reject. This is a proposal, not adoption into current PRIMARY69.

The independent subset checker binds 19 alternate translator endpoints to complete actual source/physical rows and checks all pairwise body/pad gaps of the archived 13-part selection. Minimum gaps are 0.447214 mm body and 0.195 mm pad. It does not establish a complete 46-part placement or global DRC. The bounded searches found no individual nearby 0402 site for ADV pins 11 and 12. Root source contract is coordinate free; its separately named search proposals include coordinates.

Replay subset: `python check-subset.py ../adv46-passive-contract NATIVE62.json.gz result.json` (requires Shapely). Source-construction and schema entrypoints remain in the reviewed contract folder. Four proposed exact resistor MPNs need a later deliberate body-catalog revision if actually adopted; no unknown-suffix aliases were added. Native routing and current source remain unchanged. Manufacturing approval is false.
