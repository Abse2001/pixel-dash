#!/usr/bin/env python3
"""Compile the pinned reference bus RTL and compare actual old/fixed dry-run entry points."""
import argparse,base64,hashlib,json,pathlib,re,subprocess,urllib.request

REFERENCES={
 'ccank-ms72xx_ctl.v':('c66bf24331f952a84e4a8c1d5dda7eb8f61d6b17','7fc4eaed75ac1e9719e751f3b978673bea5a796504658b4c4dbacbc708db1189'),
 'ccank-i2c_dri.v':('6622358e6cba7371eb6b5611d426659dd75b7402','56e38c2cba0b7e581b2f8cb516107cc5cfeedd1e7374809192ddfae154cc7e40'),
 'ccank-i2c_ms7210_cfg.v':('91ef3d71764258261a0398c8d8a7feede9623afe','9f9ca7c4c78a5fa816c4ba89c0695a3527ecf370c1fd9c7a58093affa5646a44')}
sha=lambda b:hashlib.sha256(b).hexdigest()
p=argparse.ArgumentParser()
for name in ['old-init','fixed-init','iverilog','vvp','ivl','output']:
 p.add_argument('--'+name,type=pathlib.Path,required=True)
p.add_argument('--reference-directory',type=pathlib.Path)
a=p.parse_args()
for key in ['old_init','fixed_init','iverilog','vvp']:
 value=getattr(a,key).resolve();assert value.is_file(),value;setattr(a,key,value)
a.ivl=a.ivl.resolve();assert a.ivl.is_dir();a.output=a.output.resolve();a.output.mkdir(exist_ok=False,parents=True);here=pathlib.Path(__file__).resolve().parent
def run(cmd):
 q=subprocess.run([str(v)for v in cmd],capture_output=True,text=True,timeout=30)
 assert q.returncode==0,(cmd,q.returncode,q.stdout,q.stderr)
 return q.stdout
sources=[];receipts=[]
for name,(blob,h) in REFERENCES.items():
 url='https://api.github.com/repos/ccank/dynamic_vision_720p/git/blobs/'+blob
 if a.reference_directory:
  raw=(a.reference_directory/name).read_bytes();origin='explicit local bytes rehashed against pinned public blob'
 else:
  req=urllib.request.Request(url,headers={'User-Agent':'ms7210-wire-order-reproducer'})
  with urllib.request.urlopen(req,timeout=25)as response:q=json.load(response)
  assert q['encoding']=='base64';raw=base64.b64decode(q['content']);origin='public Git blob API, no default-branch substitution'
 assert sha(raw)==h and hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==blob
 target=a.output/name;target.write_bytes(raw);sources.append(target)
 receipts.append({'filename':name,'url':url,'gitBlobSha1':blob,'sha256':h,'bytes':len(raw),'origin':origin})
executable=a.output/'reference-wire.vvp'
compile_out=run([a.iverilog,'-B',a.ivl,'-g2012','-s','wire_reference_tb','-o',executable,here/'wire-reference-tb.v',*sources])
(a.output/'compile.log').write_text(compile_out)
rtl=run([a.vvp,'-M',a.ivl,executable]);assert 'COMPLETE 50' in rtl
(a.output/'reference-wire.log').write_text(rtl)
observed={}
for n,k,byte in re.findall(r'^BYTE (\d+) (\d+) ([0-9a-f]{2})$',rtl,re.M):
 n,k=int(n),int(k);assert(n,k)not in observed;observed[n,k]=int(byte,16)
assert set(observed)=={(n,k)for n in range(50)for k in range(4)}
wire=[[observed[n,k]for k in range(4)]for n in range(50)]
cfg=(a.output/'ccank-i2c_ms7210_cfg.v').read_text()
logical={int(n):(int(reg,16),int(val,16))for n,reg,val in re.findall(r"8'd(\d+)\s*:\s*i2c_data\s*<=\s*\{16'h([0-9a-fA-F]+),8'h([0-9a-fA-F]+)\}",cfg)}
assert set(logical)==set(range(50))
assert wire==[[0x56,logical[n][0]&255,logical[n][0]>>8,logical[n][1]]for n in range(50)]
comparisons={}
for label,path in [('old',a.old_init),('fixed',a.fixed_init)]:
 raw=path.read_bytes();tuples=[(int(reg,16),int(val,16))for reg,val in re.findall(r'^w (0x[0-9a-fA-F]+) (0x[0-9a-fA-F]+)$',raw.decode(),re.M)]
 assert tuples==[logical[n]for n in range(50)],'Logical register table changed'
 out=run(['/bin/sh',path,'--dry-run','--bus','7','--no-reset']);(a.output/(label+'-dry-run.txt')).write_text(out)
 commands=re.findall(r'^i2ctransfer -y 7 w3@0x2b (0x[0-9a-f]+) (0x[0-9a-f]+) (0x[0-9a-f]+)$',out,re.M)
 assert len(commands)==50
 shell=[[0x56,*[int(v,16)for v in command]]for command in commands]
 mismatch=[n for n in range(50)if shell[n]!=wire[n]]
 comparisons[label]={'sourceSha256':sha(raw),'actualEntryPointExitCode':0,'registerTuplesUnchanged':True,'writesCompared':50,'mismatchedWriteIndices':mismatch,'wireBytesAt1281':shell[1]}
assert comparisons['old']['mismatchedWriteIndices']==list(range(50))
assert comparisons['fixed']['mismatchedWriteIndices']==[]
result={'scope':'Exact public reference wire replay and actual shell command bytes. No device register-field semantics, physical ACK, HDMI sampling window, hardware boot or compliance demonstrated.','referenceFiles':receipts,'testbenchSha256':sha((here/'wire-reference-tb.v').read_bytes()),'referenceInitializationAssumptions':['Only rstn_1ms power-up state initialized to zero because reference gates its reset clock; original RTL bytes unchanged.','ACK responder pulls SDA low while master releases it; no device register model.'],'referenceCompiled':True,'actualBusWaveformsDecoded':True,'completeTransactions':50,'comparison':comparisons,'referenceWireAt1281':wire[1],'iverilogSha256':sha(a.iverilog.read_bytes()),'vvpSha256':sha(a.vvp.read_bytes()),'physicalTested':False,'nativeChanged':False,'passed':True}
(a.output/'wire-order-result.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'passed':True,'writes':50,'oldMismatches':len(comparisons['old']['mismatchedWriteIndices']),'fixedMismatches':0,'reference1281':wire[1]},indent=2))
