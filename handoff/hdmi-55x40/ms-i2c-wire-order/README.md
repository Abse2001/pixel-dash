# MS7210 initializer: actual reference wire-order repair

The old MS107 initializer sent register HIGH,LOW while the public design it claims to replay sends LOW,HIGH. Comparing only the 50 logical register/value tuples missed this transformation. The minimal software repair changes only their byte emission order; all logical writes, reset, values and delays stay unchanged. Native4f, copper, CAM and the HDMI chip are unchanged.

The pinned original `ms72xx_ctl` swaps the two register bytes before its unmodified I2C FSM sends bits15..8 then7..0. This packet compiles those exact public RTL bytes with Icarus11, models an ACK-only responder and decodes all 50 complete transactions from SCL/SDA. Actual old and fixed shell `--dry-run --bus 7 --no-reset` entry points are compared against that executable reference: old50/50 mismatch, fixed50/50 match. For logical0x1281=0x04, reference/fixed bytes are `56 81 12 04`; old bytes were `56 12 81 04` (56 includes the write-address bit).

## Reproduce

Use the pinned Debian runtime from `runtime-receipt.json` or a compatible installed Icarus11. Vendor reference RTL is fetched by exact Git blob and checked with Git SHA1 plus SHA256; no vendor source is republished here. An optional `--reference-directory` supplies independently rehashed cached bytes. Extract the actual old initializer from preserved40644f6711a714ce88acf926842f15deeffb3388, then run:

```sh
git show 40644f6711a714ce88acf926842f15deeffb3388:software/am3354-cm4/overlay/usr/sbin/ms7210-init > /absolute/old-ms107-init
python3 handoff/hdmi-55x40/ms-i2c-wire-order/reproduce.py \
  --old-init /absolute/old-ms107-init \
  --fixed-init software/am3354-cm4/overlay/usr/sbin/ms7210-init \
  --iverilog /absolute/runtime/usr/bin/iverilog \
  --vvp /absolute/runtime/usr/bin/vvp \
  --ivl /absolute/runtime/usr/lib/x86_64-linux-gnu/ivl \
  --output /absolute/new-wire-replay
```

The reference reset counter uses a clock gated off during reset and otherwise starts unknown in an RTL simulator. The testbench explicitly initializes only that counter to zero as an FPGA power-up assumption; the initial uninitialized timeout is preserved. No reference RTL bytes or bus FSM are changed. The ACK responder is a digital test fixture, not a semiconductor model. This test proves reference wire replay, not manufacturer register meanings, physical ACK, actual sampling mode, hardware boot or HDMI qualification. The actual corrected MS108 build/image and independent review are archived separately; MS107 remains historical with this known defect. Manufacturing HOLD remains.
