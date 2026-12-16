from pathlib import Path
import hashlib,json,lzma,io,struct,subprocess,gzip,argparse
arg=argparse.ArgumentParser();arg.add_argument('--rootfs',type=Path,required=True);arg.add_argument('--debugfs',type=Path,required=True);arg.add_argument('--output',type=Path,required=True);a=arg.parse_args();P=Path(__file__).resolve().parent.parent;R=P.parents[2];H=lambda b:hashlib.sha256(b).hexdigest();git=lambda p:(P/p).read_bytes();receipt=json.loads(git('completed-image-receipt.json'));validation=json.loads(git('bsp-validation.json'));assert validation['passed'] and len(validation['checks'])==110 and all(q['passed'] for q in validation['checks']);assert len(validation['sourceFilesSha256'])==19
for name,h in validation['sourceFilesSha256'].items():
 expected=(R/'software/am3354-cm4'/name).read_bytes();assert H(expected)==h and gzip.decompress(git('built-sources/'+name+'.gz'))==expected
status=json.loads(git('actual-build-status.json'));assert status['exitCode']==0 and status['command'][0]=='sh' and status['command'][1].endswith('/build.sh');manifest=json.loads(git('manifest.json'))
for f,h in manifest.items():assert H(git(f))==h,(f,h)
blob=git(receipt['imageFile']);assert H(blob)==receipt['compressedSha256']=='0ec0f595c46c0afe608773fa8bfd191baac744631d38722dde68611346b35d6e';stream=lzma.LZMAFile(io.BytesIO(blob));first=stream.read(1<<20);assert first[510:512]==b'\x55\xaa';parts=[]
for i in range(4):
 entry=first[446+16*i:462+16*i];t=entry[4];start,size=struct.unpack('<II',entry[8:]);
 if t:parts.append({'type':t,'offset':start*512,'bytes':size*512})
root=next(q for q in parts if q['type']==0x83);actual=a.rootfs;assert actual.stat().st_size==root['bytes'];rh=hashlib.sha256();whole=hashlib.sha256();pos=0;buf=first
while buf:
 whole.update(buf);lo=max(pos,root['offset']);hi=min(pos+len(buf),root['offset']+root['bytes'])
 if hi>lo:rh.update(buf[lo-pos:hi-pos])
 pos+=len(buf);buf=stream.read(1<<20)
assert pos==receipt['decompressedBytes']==202375168 and whole.hexdigest()==receipt['decompressedSha256']=='b243d8e6b82398ad724a7f521c072ffb2218abc4b38f42ef07a136aa74c0915b';assert rh.hexdigest()==H(actual.read_bytes())==validation['artifacts']['rootfs.ext4']['sha256'];debug=a.debugfs;fixed=(R/'software/am3354-cm4/overlay/usr/sbin/ms7210-init').read_bytes();init=subprocess.run([str(debug),'-R','cat /usr/sbin/ms7210-init',str(actual)],capture_output=True,check=True).stdout;assert init==fixed
old=json.loads((R/'handoff/hdmi-55x40/ms-clock-polarity/bsp-validation.json').read_text());core=['MLO','u-boot.img','u-boot-spl.bin','zImage','am3354-cm4.dtb'];assert all(validation['artifacts'][n]==old['artifacts'][n] for n in core)
out={'passed':True,'actualBuildExitCode':status['exitCode'],'all110SavedStaticChecksPass':True,'all19CommittedAndArchivedSourceBytesMatchBuildReceipt':True,'allArtifactManifestDigestsVerified':True,'compressedImageSha256':H(blob),'compressedBytes':len(blob),'decompressedBytes':pos,'decompressedSha256':whole.hexdigest(),'actualRootfsPartition':root,'rootfsPartitionSha256':rh.hexdigest(),'streamedImagePartitionExactlyEqualsReadbackRootfs':True,'actualEmbeddedInitEqualsFixedSource':True,'initSha256':H(init),'allFiveCoreBootArtifactFieldsUnchangedFromMS107':True,'noRawImageDiskCopyCreated':True,'declaredRootfsInput':str(actual),'debugfsSha256':H(debug.read_bytes()),'hardwareBootTested':False,'factoryOrPhysicalQualified':False,'reviewerSha256':H(Path(__file__).read_bytes())};a.output.write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
