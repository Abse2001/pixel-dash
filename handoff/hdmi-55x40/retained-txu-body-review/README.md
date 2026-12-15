# Retained TXU0104PWR body reference

The exact TI ordering table and visually reviewed PW0014A outline establish the retained part’s conservative TOP body axes: bare 4.5 × 5.1 mm, plus permitted interlead/mold flash on each side, gives 5.0 × 5.4 mm and 1.2 mm maximum height. The 6.6 mm lead span is separate from resin/flash body. A fresh direct public TI PDF fetch matched the local source byte-for-byte; only derived facts and hashes are published.

`audit-native-axis.py NATIVE_JSON_OR_GZIP OUT --expected-sha256 SHA` checks the actual 14 source-bound port positions, pin-row pitch and body orientation. The v35 audit passes; wrong native identity and inconsistent rotation controls reject before output. The reviewed body envelope is not yet added to the frozen production catalogue; archived v35 gate counts remain unchanged. Pin function, lead geometry, mask/paste, CPL zero, electrical limits, height clearance and full native qualification remain separate. Manufacturing HOLD.
