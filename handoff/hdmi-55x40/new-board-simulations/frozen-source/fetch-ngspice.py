import urllib.request,pathlib,subprocess,lzma,hashlib,re,json
p=pathlib.Path(__file__).parent/'ngspice-runtime';p.mkdir(exist_ok=True)
(p/'gnupg').mkdir(mode=0o700,exist_ok=True)
base='https://deb.debian.org/debian/'
def get(u):return urllib.request.urlopen(base+u,timeout=30)
r=get('dists/trixie/InRelease').read();(p/'InRelease').write_bytes(r);q=subprocess.run(['gpg','--batch','--no-default-keyring','--homedir',str(p/'gnupg'),'--keyring','/usr/share/keyrings/debian-archive-keyring.gpg','--verify',str(p/'InRelease')],capture_output=True,text=True);(p/'gpgv.log').write_text(q.stdout+q.stderr);assert q.returncode==0
wanted='main/binary-amd64/Packages.xz';m=re.search(r'^ ([0-9a-f]{64}) +(\d+) '+re.escape(wanted)+r'$',r.decode(),re.M);assert m
h=hashlib.sha256();dec=lzma.LZMADecompressor();buf=b'';record=None;count=0
with get('dists/trixie/'+wanted) as f:
 while True:
  b=f.read(65536)
  if not b:break
  count+=len(b);h.update(b);buf+=dec.decompress(b)
  blocks=buf.split(b'\n\n');buf=blocks.pop()
  for block in blocks:
   if block.startswith(b'Package: ngspice\n'):record=block.decode()
assert count==int(m[2]) and h.hexdigest()==m[1] and record
fields=dict(re.findall(r'^([^ :]+): (.*)$',record,re.M));assert fields['Package']=='ngspice' and int(fields['Size'])<5*2**20
b=get(fields['Filename']).read();assert hashlib.sha256(b).hexdigest()==fields['SHA256'];deb=p/'ngspice.deb';deb.write_bytes(b);(p/'root').mkdir(exist_ok=True)
proc=subprocess.Popen(['dpkg-deb','--fsys-tarfile',str(deb)],stdout=subprocess.PIPE)
subprocess.run(['tar','-x','-C',str(p/'root'),'./usr/bin','./usr/lib','./usr/share/ngspice','./usr/share/doc/ngspice/copyright'],stdin=proc.stdout,check=True);proc.stdout.close();assert proc.wait()==0
size=sum(f.stat().st_size for f in p.rglob('*') if f.is_file());assert size<20*2**20
(p/'receipt.json').write_text(json.dumps({'officialSignedReleaseVerified':True,'indexSha256':h.hexdigest(),'package':fields,'retainedBytes':size,'workspaceOnlyNoGlobalInstall':True},indent=2)+'\n');print(fields['Version'],size)
