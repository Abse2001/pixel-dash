#!/usr/bin/env python3
"""Revised topology diagnostic; preserve alternative bank-envelope interpretations."""
import json,pathlib
p=pathlib.Path(__file__).parent
old=json.loads((p.parent/'carrier-ldo-candidate/source-budget.json').read_text())
r=json.loads((p/'electrical-contract.json').read_text())
carrier=json.loads((p.parent/'carrier-ldo-candidate/voltage-thermal-contract.json').read_text())
assert abs(old['auxiliaryInputTotalEngineeringA']-1.8029622857231078)<1e-12
oldadv=.270+1.89/(35800*(1-.0045))+.001
newadv=r['thermal']['outputCurrentEngineeringA']+.025+.000102
raw=old['rawBuckOutputTotalA']-.005+(newadv-oldadv)+.040+3.465/10000+7e-6+3.465/110000+3.465/.8e6
newrawin=raw*3.465/(4.75*.85);extracarrier=.005+3.45/(40700+7500)
extragpio=.000510+3.465/(r['gate']['softwareDisablePullupOhm']*(1-r['gate']['softwareDisablePullupTotalDeviation']))+3.465/.8e6
pgvin=2*.000210+.000070+.000024+.000020
base=old['auxiliaryInputTotalEngineeringA']-.040-old['rawBuckInputAllowanceA']+newrawin+extracarrier+extragpio+pgvin
pullups=5*3.465/(1800*.99);mainpmic=.38161999133175734+extragpio
carrierpower=carrier['thermal']['dissipationEngineeringW']+(5.1-carrier['caseScreens'][-1]['sourceLowV'])*extracarrier
assert mainpmic+pullups<.400 and base+pullups<2.245949678332043
assert 4.9-(base+pullups)*.065>4.75
out=dict(kind='HYPOTHETICAL_REVISED_SOURCE_GRAPH_NOT_NATIVE_DC',
 replacesPriorWrongAvcLdo2AndRawAdv3Allocation=True,rawBuckOutputA=raw,
 rawBuckInputEngineeringA=newrawin,advLdoInputEngineeringA=newadv,
 newCarrierPreLimiterAdv3AndDividerA=extracarrier,carrierLdoPowerEngineeringW=carrierpower,
 requiredCarrierLdoThetaAt85For125BeforeMargin=40/carrierpower,
 pmicVdd3v3BankTotalEnvelopeA=mainpmic,nativeFiveBootstrapPullupWorstA=pullups,
 bankTotalEnvelopeIncludesDriverAndBootstrapSubloads=True,
 conservativeUnchanged250AtU1PlusFiveDirectPullupsPmicA=mainpmic+pullups,
 optionalTenMilliampSensitivityPmicA=mainpmic+.010,
 optionalTenMilliampPlusConservativePullupsPmicA=mainpmic+pullups+.010,
 pmicLdo4RatedA=.400,pmicLdo2A=.050,
 auxiliarySourceBudgetBankEnvelopeEngineeringA=base,
 auxiliarySourceBudgetExtraBootstrapConservativeEngineeringA=base+pullups,
 inputLowAt4p9And65mOhmConservativeV=4.9-(base+pullups)*.065,
 postLimiterLoadAllocationA=.216,distinctAvcRawAllowanceA=.040,
 fullTwentyLineVideoDriverCapacitanceMaximumGuaranteed=False,
 gpioBankStressDefinitionAndSourcePointAllocationRequireReview=True,
 groundCurrentEfficiencyCapacitanceMarginsEngineeringNotGuarantees=True,
 physicalPass=False,commonNativePass=False,manufacturingReady=False)
(p/'revised-source-budget.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
