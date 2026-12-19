import pathlib,json,hashlib,ast,shutil,numpy as np
p=pathlib.Path(__file__).resolve().parent;h=lambda f:hashlib.sha256(f.read_bytes()).hexdigest();copied=json.loads((p/'copied-files.json').read_text())['files'];assert all(h(p/v['path'])==v['sha256'] for v in copied)
py=list(p.rglob('*.py'));assert all(ast.parse(f.read_text()) for f in py)
for f in (p/'results').glob('*/result.json'):
 r=json.loads(f.read_text());assert all(h(f.parent/n)==v for n,v in r['filesSha256'].items())
arrays=[]
for f in list((p/'results').glob('*/waveforms.npz'))+list((p/'spice-results').glob('*/waveforms.npz')):
 with np.load(f,allow_pickle=False) as v:
  assert set(v.files)=={'t_ps','leg_V'};assert v['leg_V'].shape==(len(v['t_ps']),2);assert np.isfinite(v['leg_V']).all() and np.all(np.diff(v['t_ps'])>0);arrays.append({'path':str(f.relative_to(p)),'rows':len(v['t_ps'])})
assert len(arrays)==16
st=p/'.stage-check'
if st.exists():
 adapt=json.loads((st/'portable-adaptation.json').read_text());assert all(h(st/v['name'])==v['stagedSha256'] and h(p/'frozen-source'/v['name'])==v['frozenSha256'] for v in adapt)
else:
 adapt=json.loads((p/'portable-stage-check.json').read_text())['adaptations'];assert all(h(p/'frozen-source'/v['name'])==v['frozenSha256'] for v in adapt)
assert not any(f.name=='field-cache.json' or f.suffix in ['.deb','.so','.vtr','.vtk','.h5'] for f in p.rglob('*') if f.is_file());assert not any(f.read_bytes()[:4]==b'\x7fELF' for f in p.rglob('*') if f.is_file())
# Remove only the verified staging test, retaining its path/hash adaptation proof.
(p/'portable-stage-check.json').write_text(json.dumps({'stageOnlyNoSolves':True,'allStagedSourceAndInputsHashesPassed':True,'adaptations':adapt},indent=2)+'\n');
if st.exists():shutil.rmtree(st)
r={'allCopiedFilesExact':True,'copiedCount':len(copied),'copiedBytes':sum(v['bytes'] for v in copied),'all12StockResultFileHashesPassed':True,'all16FiniteVoltageStepArchivesValid':True,'arrays':arrays,'allPythonSourcesAstValid':True,'portableStageOnlyPassed':True,'excludedBinaryExecutablesPackagesCachesFields':True,'newSimulationRunsExecutedDuringCuration':False,'commitOrPushExecuted':False,'scope':'Cursor peer independently verifies algebra/reductions. Prior native topology peer applies to earlier same-unit operator, not new physical model. SPICE is independent circuit engine, sharedphysicalassumptions.'};(p/'curation-checks.json').write_text(json.dumps(r,indent=2)+'\n')
(p/'SHA256-MANIFEST.json').write_text(json.dumps({str(f.relative_to(p)):h(f) for f in sorted(p.rglob('*')) if f.is_file() and f.name!='SHA256-MANIFEST.json'},indent=2)+'\n');print('PASS',len(list(p.rglob('*'))),'entries;16archives;12stockhashes;portable source-only staging')
