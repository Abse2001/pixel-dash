# Original MS4f power-assumption closure

Finite read-only current-accounting audit; no EM/DC solve, PET lookup, PCB/firmware change or physical pass. `review-ledger.py` binds exact4f native source rows, reconstructs the ACTUAL archived035 solver's load-construction prefix, and matches every nonempty rail's current sum to its receipt.035→4f changes connector paste only. MLO/kernel source and compiled clock/format proofs remain in the existing MS108/source-power/LCD packets; this audit does not replace them.

## Actual topology and counting

Five bucks: TPS65217D DCDC1→L_PMIC1→DDR1.35V; DCDC2→L_PMIC2→MPU1.1V; DCDC3→L_PMIC3→CORE1.1V. Two separate TLV62569 VIN-fed bucks supply CM4_3V3 and CM4_1V8. The PMIC source reaches AC/USB from VIN through TPS22918; AC has priority, so the old equal AC/USB current split is not a steady sharing guarantee. Its separate selected-AC copper replay is preserved.

PMIC LDO1→VDDS_RTC1.8V, LDO2→PMIC_LDO2, LDO3→VDD_1V8, LDO4/LS2_OUT→VDD_3V3. In default3.3 fit, selected R_GPIO_3V3 links VDD_3V3 to GPIO_IO; R_GPIO_1V8 is DNP. U_GPIO_1V8 remains physically populated, IN and EN tied to VDD_3V3, but its output link is open. Direct VIN also feeds the HDMI3.3LDO; HDMI1.2LDO cascades from HDMI3.3. DDC pullups draw VIN directly. These are actual source roles, not new architecture.

The coupled ledger correctly counts GPIO_IO once through LDO4, not once again as an independent PMIC load. It counts HDMI1.2 through the HDMI3.3 cascade, outside the PMIC, and does not count filtered AVDD currents twice: the corresponding chip sinks are replaced by equal bead-input sinks. DDR.25A controller+.35A DRAM are the.6A total, not extra atop it. Both600mA external carrier outputs are retained; internal loads bring their buck outputs to.617688754A/.600610A. Five-buck input estimates divide output power by explicit efficiency sensitivities, not by guaranteed efficiencies. LDO pass currents must be added directly, not power-scaled through buck efficiency.

## Stress versus guaranteed facts

| Item | What is established | What is not established |
|---|---|---|
| MPU1A,CORE.4A | Project rail/copper stress inputs; actual compiled rails1.1V | Not vendor maximum consumption for this600MHz workload |
| DDR.25A U1+.35A TwinDie | Project controller/DRAM stress at1.35V | Not primary-proven joint worst current for DDR400 patterns/refresh/temp |
| GPIO_IO.25A | Project bank envelope split50/50/50/100mA for banks1/3/5/6 | Not intrinsic silicon current to which every output-driver current should automatically be added; actual shunts/straps/load charging must be inside a defined envelope |
| U1 VDD_3V3.13A,VDD_1V8.175A,LDO2.05A,RTC.005A | Separate physically supplied domains in the archived model | No manufacturer workload upper bound or activity/temperature characterization supplied |
| MS7210 currents | Published Table9.2 maximum-domain figures at1080p60 used conservatively | Not a complete system600MHz/720p60 guaranteed source-current maximum; no invented frequency scaling |
| CPU600MHz,DDR400,RGB565/720p60 | Retained source/compiled configuration and default driver path | Frequencies/format do not produce a current bound; no PET or measurement result exists |
| 1.25A PMIC input/1.281A VSYS | Historical independent stress cases | Cannot be a coupled steady workload without reconciliation; current-conserving diagnostic replaces neither old receipt nor actual workload measurement |
| +10mA common PMIC IQ reserve,85/90% efficiency | Declared diagnostic sensitivities | Not guaranteed combined quiescent/hot efficiency bounds |
| LDO4 voltage corner4% | Existing engineering combination under the stated model | PMIC accuracy±2% is specified at10mA; line/load rows are1.8V/≤200mA fixtures, not a vendor-guaranteed3.3V/.384A bound |

No proven beneficial doublecount removal was found. In particular neither the.25A bank envelope nor fixed-domain.13A may simply be removed to make the connector arithmetic pass. Quiescent/leakage of populated logic, capacitors and regulators must be measured or explicitly bounded; their small modeled allowances do not turn this into an exhaustive guaranteed maximum.

## Corrected enabled/unselected-LDO accounting

Default3.3 load construction omitted U_GPIO_1V8's enabled idle branch. This is a model omission, not a circuit fault. Its selector DNP does not disable the LDO. Add a symbolic nonnegative `I_idle` to VDD_3V3/LDO4 load, PMIC input and totalVIN once; GPIO_IO and buck output powers are unchanged. Do not count the same current again as output load. Existing receipts remain frozen.

`account-idle-ldo.py --idle-input-a <nonnegative sensitivity> --output <new-json>` is the corrected entry point. It pins the archived base by a recorded hash, retains both600mA contracts and all existing internal stresses, and asserts the total/PMIC deltas are exactly the added current independent of efficiency. `accounting-replay.json` exercises0/33µA/40µA/1mA plus rejection of negative current. The33/40µA values are datasheet no-load fixtures;1mA is only a project sensitivity, not an adopted bound.

TLV755P SBVS320D p5 IGND max40µA at−40..125°C/IOUT0 is under table default VIN=VOUTnom+.5V or2V (whichever greater);33µA is the≤85°C row. These are not universal actualVIN3.3V bounds or guarantees for capacitor leakage/EN current/all transitions. Include total enabled branch current in measurement. The ideal lowVIN joint stress rises from1.846809803A to1.846849803A at the illustrative40µA value; the failed1.8A necessary aggregate screen is unchanged in direction. No additional DC solve is warranted to decide that fact.

## Actionable measurement envelope

Maintain600mA **each** CM4 output and its±2.5% requirement. Keep the old full internal stress failure visible. A separately measured actual-workload envelope may establish whether the present software/profile can operate within contacts; it does not waive that stress failure or silently change the contract.

At VIN4.75V, current-conserving necessary aggregate condition is
`I_PMIC + I_BUCK3_input + I_BUCK18_input + I_HDMI_and_DDC_direct + other_actual_input <=1.8A`.
Measure branch currents directly, including idle/IQ/leakage, rather than assuming converter efficiency. With archived internal/carrier loads and its directVIN.080222256A, purely conditional common carrier-buck efficiencies1/.90/.85/.80 leave maximum PMIC inputs1.063047/.990077/.947153/.898864A respectively. `I_idle` and any other previously omitted direct loads consume that allowance. These numbers are test-planning arithmetic, not ratings or permission to tune efficiency.

Measure simultaneous branch currents, six input-contact currents and their uncertainties at minimum/nominal/maximum module input; ramp protected output loads and activity without exceeding any contact/current/thermal limit. Include CPU/DDR stress,720p60 RGB565 display,SD/USB/network use appropriate to the declared profile, both-low I2C/DDC conditions, and representative idle. Record actual active formats, clock/OPP settings, board/cap/regulator/connector temperatures and all peripheral/cable loads. Do not infer a maximum from one typical workload. Include startup, shutdown and load-step input peaks separately; DC algebra is not their bound.

Each VIN contact's measured current plus uncertainty must remain≤.300A; total≤1.8A is necessary only. Define measured imbalance k=6*Imax/Itotal: then Itotal≤1.8/k, without presuming k=1. Output600mA through each two-contact pair similarly requires each contact≤.300A; modeled.300/.300 load assignment is not a physical sharing proof. Check return contacts and connector temperature≤85°C including current-caused rise; no85°C ambient board rating is invented. Published maximum contact resistance is90mΩ; characterize actual losses/sharing and voltage at the precise required module/carrier boundary rather than pretending the old copper-only model included contact loss.

Capture PMIC input,VSYS and all output rails with branch currents to reconcile power balance; selected AC carries the PMIC current, not the old.625/.625 split. Measure LDO4 output/dropout/temperature at actual3.3V current, both HDMI LDO thermal paths, local5buck ripple/inductor current and cap effective behavior using the existing application checklist. Default3.3 avoids the selected1.8GPIO thermal stress, but does not prove the assembled default thermal path. AM3354 D-grade90°C junction and actual cap/connector case-temperature limits still apply.

If the protected setup reaches a contact limit before both required loads and declared workload are delivered, the current architecture has not met that operating contract; record the precise limiting load/current/temperature instead of calling it a tolerance waiver. No component/topology change is recommended by this finite audit. Physical source-current/contact/thermal measurements remain irreducible; no measured data is present here.
