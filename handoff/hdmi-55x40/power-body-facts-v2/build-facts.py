#!/usr/bin/env python3
"""Exact selected power parts; source/retirement facts, no native mutation."""
import json,pathlib,hashlib,re
p=pathlib.Path(__file__).parent
sources={}
def src(name,path,url,pages,notes):
 f=pathlib.Path(path);sources[name]=dict(url=url,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),bytes=f.stat().st_size,pdfPages=pages,notes=notes)
src('tnpu','/workspace/tnpue3.pdf','https://www.vishay.com/docs/28779/tnpu_e3.pdf',[3,8],'Rev04-Mar2025; ordering accepts either exact PN or product description; BODYmaxlength1.70 for0603, unlikeTNPW1.60')
src('tnpw','/workspace/hdmi-passive-research/tmp/pdfs/vishay-tnpw-e3.pdf','https://www.vishay.com/docs/28758/tnpw_e3.pdf',[4,15],'Rev10-Apr2026; puretinED;0402max100k,0603max332k,0805max1M; no aliasesinvalidoldparts')
src('lt3045','/workspace/hdmi-carrier-ldo-review/LT3045.pdf','https://www.analog.com/media/en/technical-documentation/data-sheets/LT3045.pdf',[29],'DD10+EP body3.10square,H.80; EPflashnote concernsEP, notbodyexpansion')
src('lt3041','/workspace/hdmi-carrier-ldo-review/LT3041.pdf','https://www.analog.com/media/en/technical-documentation/data-sheets/lt3041.pdf',[36],'DE14+EP horizontalcanonical4.10x3.10,H.80; EPflashnote notbodyexpansion')
src('ltc2962','/workspace/hdmi-ltc2962.pdf','https://www.analog.com/media/en/technical-documentation/data-sheets/LTC2962-2963-2964.pdf',[18],'UD16+EP; EPflashnote notexternalbody; H.75±.05')
src('tmux','/workspace/hdmi-tmux1511.pdf','https://www.ti.com/lit/ds/symlink/tmux1511.pdf',[36],'RSV0016A1.9x2.7/H.55, noexternalmoldflashallowanceintheprintednotes')
src('efuse','/workspace/tps25947.pdf','https://www.ti.com/lit/ds/symlink/tps25947.pdf',[72],'RPW0010A2.1square,H1.0; noexternalmoldflashallowanceintheprintednotes')
src('limiter','/workspace/tps2553.pdf','https://www.ti.com/lit/ds/symlink/tps2553.pdf',[36],'DBV0006Abare1.75x3.05;excludes.25mmflashPERside→2.25x3.55;H1.45')
src('aup','/workspace/hdmi-aup1g07.pdf','https://www.ti.com/lit/ds/symlink/sn74aup1g07.pdf',[3,4,5,15,32,33],'SCES591JJune2014;DCKpinmap3/32visuallyreviewed; .25mmflashPERside;TA-40..85not125')
src('cset','/workspace/hdmi-cl10b105-spec.pdf','https://product.samsungsem.com/part/download.do',[1,2],'publicPOSTmasterKeyCL10B105KA8NNN&type=specsheet;exactCL10B105KA8NNNC,issuedApr09.2024;1u25V±10X7R')
src('retained-cap','/workspace/hdmi-cl10a106-spec.pdf','https://product.samsungsem.com/part/download.do',[1,2],'publicPOSTmasterKeyCL10A106KP8NNN&type=specsheet;exactCL10A106KP8NNNC,issuedDec04.2026;10u10V±10X5R')
src('bead','/workspace/hdmi-mpz1608-primary.pdf','https://product.tdk.com/en/catalog/datasheets/beads_commercial_power_mpz1608_en.pdf',[2,6],'20261130;220Ω±25%@100MHz;DCR.05Ωmax;2.2A≤85producttemp,derateto125;temperaturerangeincludesselfheating')
facts={}
def add(mpn,body,height,source,axis='canonicalTOPXlength/Ywidth; worldrotation90 swapsXY;BOTTOMreflectiondoesnotchangedimensions',**extra):facts[mpn]=dict(canonicalMaxBodyXYmm=body,maxHeightMm=height,sourceId=source,axisContract=axis,**extra)
add('LT3045IDD#TRPBF',[3.1,3.1],.8,'lt3045',pinReference='horizontalTOPpin1bottomleft; existingverticalgenerator270thenBOTTOMmirror')
add('LT3041ADE#TRPBF',[4.1,3.1],.8,'lt3041',pinReference='horizontalTOPpin1bottomleft; actualcarrierfragment180')
add('LTC2962HUD#TRPBF',[3.1,3.1],.8,'ltc2962')
add('TMUX1511RSVR',[1.9,2.7],.55,'tmux',axis='nativecanonicalx1.9/y2.7; TOPreferencepin1leftupper atx-.75/y+.6 manufacturerland; rotation90swaps')
add('TPS259470LRPWR',[2.1,2.1],1.0,'efuse')
add('TPS2553DBVR',[2.25,3.55],1.45,'limiter',includesExternalFlashPerSideMm=.25,bareBodyXYmm=[1.75,3.05])
add('SN74AUP1G07DCKR',[1.9,2.65],1.1,'aup',includesExternalFlashPerSideMm=.25,bareBodyXYmm=[1.4,2.15],operatingFreeAirTemperatureRangeC=[-40,85],not125CGrade=True)
add('CL10B105KA8NNNC',[1.7,.9],.9,'cset',capacitanceFarad=1e-6,ratedVoltageV=25,temperatureRangeC=[-55,125],formalHotBiasedCeffGuaranteed=False)
add('CL10A106KP8NNNC',[1.7,.9],.9,'retained-cap',capacitanceFarad=10e-6,ratedVoltageV=10,temperatureRangeC=[-55,85],formalHotBiasedCeffGuaranteed=False,retainedMpnNotSubstitution=True)
add('MPZ1608S221ATA00',[1.75,.95],.95,'bead',DcrReferenceMaxOhm=.05,hotDcrGuaranteed=False,impedanceAt100MHzOhm=220,ratedCurrentAtProductTempTo85CA=2.2,currentDeratesToZeroAt125C=True,recommendedLand={'twoPadsMm':[.6,.8],'centersXmm':[-.7,.7]})
# Only selected-validnames: do not family-prefixacceptnativehistoricalinvalidcodes.
selected=set()
for rel in ['adv-pg-candidate/source-netlist-contract.json','carrier-ldo-closeout-candidate/replacement-power.fragment.json','raw-buck-x7r22-candidate/raw22.fragment.json','adv-quiet-star-candidate/quiet-star.fragment.json']:
 d=json.loads((p.parent/rel).read_text())
 if isinstance(d,list):selected.update(q['manufacturer_part_number'] for q in d if q['type']=='source_component' and q.get('manufacturer_part_number'))
 else:selected.update(q.get('mpn',q.get('manufacturerOrderDescription','')) for q in d['parts'].values())
selected.update(['TNPU060318K2HWEA00','TNPU060318K7HWEA00','TNPU060318K5HWEA00','TNPU06037K50HWEA00'])
for mpn in sorted(selected):
 if mpn.startswith('TNPW'):
  m=re.fullmatch(r'TNPW(0402|0603|0805)([0-9RK M]+)B[EY]ED',mpn.replace(' ',''));assert m,mpn
  size,val=m.groups();value=float(val.replace('R','.').replace('K','.').replace('M','.'))*(1000 if 'K'in val else 1e6 if'M'in val else 1);assert value<=dict({'0402':100000,'0603':332000,'0805':1000000})[size],mpn
  add(mpn,dict({'0402':[1.05,.55],'0603':[1.6,.95],'0805':[2.1,1.4]})[size],.4 if size=='0402' else .55,'tnpw',resistanceOhm=value,availabilityVerified=False)
 elif mpn.startswith('TNPU0603'):
  add(mpn,[1.7,.95],.55,'tnpu',manufacturerAcceptsProductDescription=True,availabilityVerified=False)
oldraw=(p.parent/'package-body-facts/reviewed-package-facts.json').read_bytes();old=json.loads(oldraw)
for mpn in ['SN74LVC1G07DCKR','TLV62569DBVR']:
 family=old['families'][old['exactManufacturerPartMappings'][mpn]['family']];source='prior-'+family['visuallyReviewedSource'];sources[source]=old['sources'][family['visuallyReviewedSource']];sources[source]['pdfPages']=[family['pdfPage']]
 add(mpn,family['conservativeBodyXYIncludingFlashMaxMm'],family['seatedPackageHeightMaxMm'],source,includesExternalFlashPerSideMm=family['excludedPlanFlashPerSideMaxMm'])
caps=json.loads((p.parent/'adv-pg-candidate/selected-cap-primary-facts.json').read_text())
for mpn,cap in caps['facts'].items():
 source='cap-'+mpn;sources[source]=dict(url=cap['productPage'],sha256=cap['sha256'],pdfPages=[1],notes='Exactmanufacturerreference-sheetreceipt inselected-cap-primary-facts.json')
 body=cap['canonicalMaxBodyLengthWidthHeightMm'];add(mpn,body[:2],body[2],source)
r=dict(kind='SELECTED_POWER_BODY_FACTS_NOT_ALL_NATIVE_CATALOG',sources=sources,exactSelectedPartFacts=facts,oldInvalid0402AndPbBearingCodesNotAliased=True,bodyFactAloneNotClearanceOrTemperaturePass=True,undersideSpacingNotQualified=True,manufacturingApproval=False)
(p/'facts.json').write_text(json.dumps(r,indent=2)+'\n');print('facts',len(facts),'sha',hashlib.sha256((p/'facts.json').read_bytes()).hexdigest())
