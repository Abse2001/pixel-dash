#!/usr/bin/env python3
"""Verify embedded baseline against actual available Git source, without edits."""
import json,gzip,subprocess,hashlib,sys
from pathlib import Path
root=Path(sys.argv[1]);out=Path(sys.argv[2]);b=json.loads(gzip.decompress((root/'source/pipeline/module/frozen-inputs/baseline-model.json.gz').read_bytes()));rows={}
for key in ['plan','routes','pours']:
 rel='source/pipeline/module/'+key+'.json';ref=b['commit']+':'+rel;raw=subprocess.check_output(['git','-C',str(root),'show',ref]);rows[key]=dict(gitBlob=subprocess.check_output(['git','-C',str(root),'rev-parse',ref],text=True).strip(),gitBytesSha256=hashlib.sha256(raw).hexdigest(),canonicalEqualsEmbeddedBaseline=json.loads(raw)==b[key]);assert rows[key]['canonicalEqualsEmbeddedBaseline']
out.write_text(json.dumps(rows,indent=2)+'\n')
