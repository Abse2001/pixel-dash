# Independent ADV3 current-limited RC source review

Conditional source-integration ACK for the separate root RC proposal, reviewed
against its final generated packet (source history through `e84bee249f6ac260f523300f3b41a5333e7d4b85`).
The frozen PRIMARY95 contract remains unchanged. This does not adopt RC into a
native board or qualify the assembly.

`review.py` independently calculates the voltage/PG and continuous resistor
corners with Decimal arithmetic, checks exact component/value semantics, and
rejects the old 40.7k PG value, an unlimited resistor fault and a 20mA receiver
load assumption. The 17.706280mV release margin reproduces the proposed source
interface. Input hashes are in `review.json`.

The manufacturer TPS22950 primary is SLVSFJ2B, SHA
`e0f4f5766ba30309af96287e20345b34b38986da59bb0e644bf5401e009c0c66`.
Pages5–7 distinguish recommended TJ≤150°C / TA≤125°C from electrical-table
temperature and load fixtures. Consequently the 150°C theta calculation is a
reference operating ceiling, not proof of mounted temperature or a guarantee
of all table values at arbitrary bias. Always-ON reverse blocking does not turn
typical response timing into a guaranteed no-backfeed transient.

Replay without writing a native circuit:

```sh
python review.py PATH/adv3-current-limited-rc-candidate FRESH-review.json
```

Explicit adoption must retire the existing inductor once, apply the PG40K2
source ECO, add the separate 1mA PRE-filter reserve to the common load graph,
bind current endpoint taps and rerun same-revision source/native/DC/DRC/CAM
checks. Receiver current, RF filtering, hot capacitance, startup/collapse,
short-response/pulse limits and mounted thermal measurements remain open.
Manufacturing HOLD.
