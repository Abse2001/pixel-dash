# Supplemental mounting-hole clearance screen

The recovered base957 and both fitted850/5f0native inputs pass an explicitly conservative project0.200mm nominal NPTH-to-all-copper screen. This closes a geometric coverage gap without inventing a universal JLCPCB rule. The current official table explicitly specifies NPTH-to-track0.2mm; its pad annular-ring recommendation is a different category. Supplier/process acceptance and physical tolerances remain separate.

Across all four mounting bores and all layers, the minimum analytic gaps are: track0.243974mm, pad1.171460mm, via land0.526250mm and pour0.370465mm. Use the per-revision receipt as authority; it binds the actual native bytes, primitive producer and staged label inputs. All three runs return exit0. The actual negative control inserts a track at0.1999mm from a mounting-hole wall and is rejected at0.19990000000001mm, before any manufacturing claim. Its transient modified native50MB input is not retained.

Run `audit-npth-all-copper.py NATIVE MODULE --expected-native-sha256 SHA`. MODULE must contain the actual `audit-native-dfm.py`, source-bound plan and routes used for the other native checks. The tool executes only that producer's exact hash-recorded primitive-construction prefix, guarded by its explicit boundary marker; it does not execute or substitute its other clearance verdicts. Distances use native BREP polygons, analytic circles/capsules and rotated pads. Unsupported geometry fails in the producer. Existing manufacturing omission of TP_ pads is retained. This screen does not edit native bytes or qualify finished process tolerances.

For a layout change, rerun on the actual new native hash. Do not transfer these receipts to a relocated regulator, replaced transmitter or revised plane geometry.
