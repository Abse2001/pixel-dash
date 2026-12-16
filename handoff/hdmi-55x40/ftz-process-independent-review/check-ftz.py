#!/usr/bin/env python3
from pathlib import Path
import hashlib,json,tarfile,re,subprocess,math
p=Path('/workspace/hdmi-ms-waveform-review');h=Path(__file__).resolve().parent;sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha((p/'upstream-ftz.c').read_bytes())=='a40fb48f2aa2e4ec1718f6686da09c09a12be8553280256d53524b9e92648d21'
assert sha((p/'libupstream_ftz.so').read_bytes())=='107c5525d8e77822327cb18b6f36968824fd6bd531674cdf36bb7c925d3ec84c'
deb=p/'debian.tar.xz';assert sha(deb.read_bytes())=='b164b1b7da9e3c9955f9f6d6478e13f2b528f6f62ce53fd2f086ace54ce7972c'
with tarfile.open(deb)as t:
 m=next(m for m in t.getmembers()if m.name=='debian/rules');rules=t.extractfile(m).read();assert b'-DSSE_CORRECT_DENORMALS=0'in rules
blocks=[]
with tarfile.open('/workspace/hdmi-ms-aabb-runtime/pinned-source.tar.bz2')as t:
 for tail in ['/engine_sse.cpp','/engine_multithread.cpp']:
  m=next(m for m in t.getmembers()if m.name.endswith(tail));s=t.extractfile(m).read();pattern=rb'#ifndef SSE_CORRECT_DENORMALS\s+unsigned int oldMXCSR = _mm_getcsr\(\);.*?_mm_setcsr\( newMXCSR \);.*?#endif';matched=re.search(pattern,s,re.S);assert matched is not None and b'oldMXCSR | 0x8040'in matched[0];blocks.append(dict(member=m.name,sha256=sha(s),guardedBlockSha256=sha(matched[0]),compileGuardIsIfndef=True))
# Inspect instructions/imports without executingshim,helper orfieldsolver.
dis=subprocess.check_output(['objdump','-d','--disassemble=upstream_default_denormal_mode',str(p/'libupstream_ftz.so')],text=True);assert len(re.findall(r'\bstmxcsr\b',dis))==2 and len(re.findall(r'\bldmxcsr\b',dis))==1 and 'or     $0x8040,%eax'in dis
assert not subprocess.check_output(['nm','-D','--defined-only',str(p/'libupstream_ftz.so')],text=True).strip(),'Unexpected symbol interposition'
imports=subprocess.check_output(['readelf','-Ws',str(p/'libupstream_ftz.so')],text=True);undef=[l for l in imports.splitlines()if ' UND 'in l];assert any('fprintf@'in l for l in undef)
parentProof=[]
for f in [Path('/workspace/hdmi-ms-em-runtime/root/usr/bin/openEMS'),Path('/workspace/hdmi-ms-em-runtime/root/usr/lib/x86_64-linux-gnu/libopenEMS.so.0.0.35')]:
 code=subprocess.check_output(['objdump','-d',str(f)],text=True);instructions=[l for l in code.splitlines()if re.search(r'\b(?:ldmxcsr|stmxcsr)\b',l)];assert not instructions;parentProof.append(dict(file=str(f),sha256=sha(f.read_bytes()),explicitMxcsrInstructions=0))
arrays=[]
for case in ['old','baseband']:
 assert (p/(case+'.json')).read_bytes()==(p/('ftz-'+case+'.json')).read_bytes()
 for typ in ['V','I']:
  a=p/(case+'-'+typ+'.f32');b=p/('ftz-'+case+'-'+typ+'.f32');assert a.read_bytes()==b.read_bytes();arrays.append(dict(case=case,type=typ,sha256=sha(a.read_bytes()),byteIdentical=True))
def lines(name):
 rows=[]
 for line in (p/name).read_text().splitlines():
  m=re.fullmatch(r'csr=([0-9a-f]+) sub=(\S+) normal=(\S+)',line);assert m;rows.append(dict(csr=int(m[1],16),subnormalResult=float.fromhex(m[2]),normalResult=float.fromhex(m[3])))
 return rows
before=lines('fp-default.log');after=lines('fp-ftz.log');assert len(before)==len(after)==2
assert all(v['subnormalResult']!=0 for v in before)and all(v['subnormalResult']==0 for v in after)and all(x['normalResult']==y['normalResult']for x,y in zip(before,after));assert all(v['csr']&0x8040==0x8040 for v in after)
# Integerbitoperation preservesallotherbits for any validincomingCSR.
assert all(((csr|0x8040)&~0x8040)==(csr&~0x8040)for csr in range(65536))
result=dict(scope='Static package/source/ELF plus frozenmicrotest/source-array review only. No newnativeprocess,fieldsolver,benchmark,operatororDUTtest performed.',sourceSha256=sha((p/'upstream-ftz.c').read_bytes()),shimSha256=sha((p/'libupstream_ftz.so').read_bytes()),debianArchiveSha256=sha(deb.read_bytes()),rulesSha256=sha(rules),upstreamBlocks=blocks,actualNativeBinariesNoExplicitMxcsrSetup=parentProof,shimConstructorDisassembly=dis,undefinedSymbols=undef,allOther16bitMxcsrBitsPreservedByOr=True,arrays=arrays,metadataBothByteIdentical=True,microtestMainAndPthreadBefore=before,microtestMainAndPthreadAfter=after,thresholds=dict(float32MinNormal=2.0**-126,float32MinSubnormal=2.0**-149,float64MinNormal=2.0**-1022,float64MinSubnormal=2.0**-1074),threadScope='MXCSR isthreadlocal; constructor setsmain beforemain; subsequentpthread inheritance demonstrated only byfrozenmicrotest. Actualengineworkers/any earlierconstructor threads requireseparatecoverage.',broaderTimingScope='Constructor changesFPmode beforegeometry/operatorloading, earlierthanupstreamengine/workerblocks; affectsallSSE/SSE2operations inchild, notonlyenginekernel.',noGlobalNumericalErrorBound=True,actualPairedFieldParityPending=True,performanceGainEstablished=False,debianBugClaim=False,boardQualified=False)
(h/'peer.json').write_text(json.dumps(result,indent=2)+'\n');print('PASS package guard semantics, constructorCSR-only effect,4array+metadata parity; pairedfield/performance evidence PENDING')
