This separately named model replaces the earlier SA-strap GND reference with the actual MS7210 exposed GND pad (E_PAD, pin65). Original PCB geometry is unchanged.

Each source star connects through a raised, zero-Y cap-plane branch to the center X coordinate of E_PAD, retaining that port’s star Y coordinate. Its vertical post lands entirely inside the native exposed pad. This avoids assuming the SA strap is the device return. The roughly4.5mm virtual return still has inductance; no device-ground, full deembedding or compliance claim follows. Receiver returns use adjacent native J2 GND pads.

Actual serialization: 6,326,112 nodes, raw deck SHA8e8766cecfd99d4bc028bbc78255bfc3e9d2011c606da832678e7f06b3697673. Static projections preserve all native copper and16signal/eightGNDcontact footprints with zero foreign surface intersection. Four forward drive recipes alter only the two excitation properties; undo restores every other model byte. No reverse matrix or reciprocity result is implied.

The frozen original producer made the current deck. Independent review found unsupported future options: nonzero receiverCdiff emitted no capacitor, and nominal planar conductivity left via barrels PEC. A separate strict producer now rejects those, plus nonzero loss until reviewed, before reading inputs or creating output. Three actual rejection controls and exact source equivalence are retained. The current PEC/Cdiff0/loss0 control is unaffected.

Native operator proof is in progress separately; no marching pass is claimed by this checkpoint. Memory allowance4GiB is a measured computational budget within a16GiB cgroup, not an electrical tolerance.
