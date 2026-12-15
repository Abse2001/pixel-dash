# Source-only inductance correction

Native `14583095` differs from `d694cab8` in one source component only: L_CM4_3V3_PRECISE becomes simple_inductor with explicit 4.7e-7 H. This matches the independently corrected power fragment `8e887c68`. All physical and other records remain identical; the strengthened source-binding audit and current native schema pass. Existing geometry failures remain unchanged.

The native stage producer also now requires explicit passive units rather than selecting capacitor/inductor defaults. All 56 currently generated passive values remain numerically identical. 1 uF and 47 nH examples parse correctly; missing units, unit mismatch and malformed suffixes reject. These checks do not choose exact MPNs or qualify footprints.
