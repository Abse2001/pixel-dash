New grounded AIR reference; no PCB or device qualification.

The differential reference uses two50Ωsource legs and two known-load legs tied to a finitePECplane. The25/100/400Ωdifferential standards and independent200Ωholdout share exact geometry, mesh, contacts and excitation; only loadR changes. NativePECedge contraction verifies bothlegresistance, zeroPECbypass, and continuousstar/groundplane. Actual80,000step captures use fixed1e-100sentinel and complete~1.4416ns; no fielddumps or physicalresidualchase.

74.25MHz–10GHz differential calibration has max independentholdout absoluteΓerror1.79115e-5 and Nortoncurrenterror3.55282e-7. This AIR calibration is NOT transferred to the wholeboard. The100Ωcommon-mode case is a normalizationcontrol (25ΩCM), not a three-standardCMcalibration. Matched100diff HvsV/R RMSerror0.0484%; CM0.1535%; unwantedmodeRMS1.76e-7 inCM. Loadend/peak~0.0114% and last20%V²/Rproxy~5.8e-8; thesearecapturedtailmetrics, not an unseentailguarantee.

Theoriginal10µΩabsoluteguard rejected a200Ωleg with29.6µΩdifference from Float32nativecoefficients. Failure/code retained; replacementguard1ppmrelative allows actual0.148ppmquantization, while zeroPECbypass and alltopologyrequirements remain. This is numericalprecision, not physicalelectricaltolerance. Actualnegativecontrol removesonlythePECplane; a separateextended-planegraphcheckrejectsit, while theproperplanecontrolpasses. No secondEMsolver ran.

Archives contain actualwaveforms/operators/decks/receipts. Extracteacharchiveinto its original hdmi-ms-grounded-airCASE directory and verify manifest hashes. Producers/checkers/runtime hash are preserved; inspect hardcodedworkspace locations before relocating. Source AIRparentdeck is included. Each run enforces2GiBfree, bounded600s, oneEMprocess and nofielddumps.
