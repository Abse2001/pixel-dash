#!/usr/bin/env python3
"""Recreate locally extracted pinned runtime packages; never installs system packages."""
import argparse,pathlib,json,urllib.request,hashlib,subprocess,shutil
p=argparse.ArgumentParser();p.add_argument('directory',type=pathlib.Path);a=p.parse_args();here=pathlib.Path(__file__).resolve().parent
assert not a.directory.exists();a.directory.mkdir();(a.directory/'root').mkdir()
urls=json.loads((here/'runtime-package-urls.json').read_bytes());r=json.loads((here/'runtime-receipt.json').read_bytes())
for row in r['packages']:
 assert shutil.disk_usage(a.directory).free-row['bytes']>2**31,'2GiB reserve'
 dest=a.directory/row['file'];urllib.request.urlretrieve(urls[row['file']],dest)
 assert hashlib.sha256(dest.read_bytes()).hexdigest()==row['sha256']
 # Inspect installed size before extraction, retaining disk headroom throughout.
 size=int(subprocess.check_output(['dpkg-deb','-f',str(dest),'Installed-Size']))*1024
 assert shutil.disk_usage(a.directory).free-size>2**31,'2GiB extraction reserve'
 subprocess.run(['dpkg-deb','-x',str(dest),str(a.directory/'root')],check=True);dest.unlink()
for name,h in r['extractedFiles'].items():assert hashlib.sha256((a.directory/'root'/name).read_bytes()).hexdigest()==h,name
print('All pinned runtime package/extracted-file hashes verified; local extraction only.')
