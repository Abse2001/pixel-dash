"""Fixed native gate contracts. Caller manifests cannot create their own exemptions."""
import gzip,hashlib,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
REGISTRY_SHA256='649662aad65e49f123a1508ae6b2bdbcee616b672d855abdda36de2f608bf295'
CATALOG_SHA256='08e91abd66e193cf6f3b6d933f9eb5f89f2e5219ad70b8c129503bba97f18cac'
PACKAGE_ENVELOPE_CONTRACTS_SHA256='581bb13914104e85abd3405962a9c5b3b9699bace5f9b56b3503329eef140914'
BASE_SHA256='7a6b0ad2826a9003a0c292847b4cc77396616909fc3547a544e917f00fbb568b'
PROTECTED={'J1','J2','U1','U_DDR'}
def digest(data):return hashlib.sha256(data).hexdigest()
def canonical(row):return digest(json.dumps(row,sort_keys=True,separators=(',',':')).encode())
def pinned(path,expected):
 b=path.read_bytes()
 if digest(b)!=expected:raise ValueError('Reviewed contract digest mismatch: '+path.name)
 return json.loads(b)
def local_review(path):
 p=(ROOT/path).resolve()
 if not p.is_relative_to(ROOT) or not p.is_file():raise ValueError('Review evidence must be an existing in-repository file')
 return p
def source_projection(rows,ref):
 src={q['source_component_id']:q for q in rows if q['type']=='source_component'};ids={q['pcb_component_id'] for q in rows if q['type']=='pcb_component' and src[q['source_component_id']]['name']==ref}
 return sorted((q for q in rows if q['type']=='pcb_smtpad' and q['pcb_component_id'] in ids),key=lambda q:q['pcb_smtpad_id'])
def review_contract(manifest,rows,native_sha):
 registry=pinned(HERE/'native-review-registry.json',REGISTRY_SHA256)
 if registry.get('schemaVersion')!=1:raise ValueError('Unsupported review registry')
 changes=manifest.get('reviewedLandChanges',[])
 if not isinstance(changes,list) or any(not isinstance(x,str) or not x for x in changes) or len(set(changes))!=len(changes):raise ValueError('Explicit unique land reference list required')
 if set(changes)&PROTECTED:raise ValueError('Protected land references cannot be exempted')
 if 'virtualSourceExceptions' in manifest:raise ValueError('Manifest-created virtual source exceptions forbidden')
 requested=manifest.get('nativeReviewRecord')
 if requested is None:
  if changes:raise ValueError('Land exemptions require independently registered native review record')
  return {'landChanges':[],'virtualSources':[],'registrySha256':REGISTRY_SHA256,'recordSha256':None}
 registered=registry['recordsByNativeSha256'].get(native_sha)
 if not registered or requested!=registered:raise ValueError('Unregistered native review record')
 record=pinned(local_review(registered['path']),registered['sha256'])
 if record.get('schemaVersion')!=1 or record.get('nativeSha256')!=native_sha or record.get('reviewerRole')!='independent-engineering-review':raise ValueError('Independent review identity mismatch')
 evidence=record.get('evidence',[])
 if not isinstance(evidence,list) or not evidence:raise ValueError('Independent review evidence required')
 for e in evidence:
  if not re.fullmatch('[a-f0-9]{64}',str(e.get('sha256',''))) or digest(local_review(e['path']).read_bytes())!=e['sha256']:raise ValueError('Independent evidence digest mismatch')
 lands=record.get('landChanges',[]);virtual=record.get('virtualSources',[])
 if not isinstance(lands,list) or not isinstance(virtual,list) or sorted(x.get('reference') for x in lands)!=sorted(changes):raise ValueError('Land request does not match independently registered review')
 if lands:
  b=gzip.decompress((ROOT/'handoff/hdmi-55x40/layout-118.circuit.json.gz').read_bytes())
  if digest(b)!=BASE_SHA256 or record.get('baselineNativeSha256')!=BASE_SHA256:raise ValueError('Independent baseline identity mismatch')
  baseline=json.loads(b)
  for row in lands:
   ref=row['reference'];old=source_projection(baseline,ref);new=source_projection(rows,ref)
   if ref in PROTECTED or not old or len(row.get('reason',''))<20 or canonical(old)!=row.get('baselinePadsSha256') or canonical(new)!=row.get('candidatePadsSha256'):raise ValueError('Land review does not bind exact baseline/candidate pads: '+ref)
 sources={q['source_component_id']:q for q in rows if q['type']=='source_component'};seen=set()
 for row in virtual:
  sid=row.get('sourceComponentId');s=sources.get(sid)
  if sid in seen or not s or row.get('kind')!='simulation-only-source' or s.get('ftype') not in {'simple_power_source','simple_voltage_source','simple_current_source'} or canonical(s)!=row.get('sourceComponentSha256') or len(row.get('reason',''))<20:raise ValueError('Unsupported individually reviewed nonphysical source')
  seen.add(sid)
 return {'landChanges':lands,'virtualSources':virtual,'registrySha256':REGISTRY_SHA256,'recordSha256':registered['sha256']}
def body_catalog():
 catalog=pinned(HERE/'native-body-catalog.json',CATALOG_SHA256)
 contracts=pinned(HERE/'native-package-envelope-contracts.json',PACKAGE_ENVELOPE_CONTRACTS_SHA256)
 if contracts.get('schemaVersion')!=1:raise ValueError('Unsupported package-envelope contract schema')
 for mpn,entry in catalog['byMpn'].items():
  kind=entry.get('profileKind')
  if kind is None:continue
  if kind!='conditional-package-occupied-envelope':raise ValueError('Unsupported reviewed envelope kind')
  c=contracts['contracts'].get(entry.get('reviewedEnvelopeContractId'))
  if not c or c.get('exactMpn')!=mpn or c.get('profileKind')!=kind or c.get('occupiedMaxMm')!=entry.get('bodyMaxMm') or c.get('heightMaxMm')!=entry.get('heightMaxMm'):raise ValueError('Package occupied envelope contract mismatch')
  if c.get('incomingInspectionRequired') is not True or entry.get('incomingInspectionRequired') is not True or c.get('manufacturerUniversalBodyMaximumClaim') is not False or entry.get('manufacturerUniversalBodyMaximumClaim') is not False:raise ValueError('Conditional envelope cannot imply manufacturer body guarantee or waive inspection')
  a=c.get('inspectionAcceptance',{})
  if a.get('allAssembledPartMaterialIncludingLeadsAndFlashMustFitEnvelopeMm')!=c['occupiedMaxMm']+[c['heightMaxMm']] or a.get('rejectOrReworkIfExceeded') is not True or a.get('actualLotInspectionRecorded') is not False:raise ValueError('Unreviewed conditional inspection policy')
 return catalog
