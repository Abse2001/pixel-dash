"""Read-only original4f source-bound auxiliary interface audit; no electrical pass."""
import argparse,gzip,hashlib,json,pathlib
p=argparse.ArgumentParser();p.add_argument('native');a=p.parse_args();raw=gzip.open(a.native,'rb').read() if a.native.endswith('.gz') else pathlib.Path(a.native).read_bytes();sha=lambda b:hashlib.sha256(b).hexdigest();assert sha(raw)=='4f2e744a0f35f57475efc886d1ac2d98cfc23ae2637bb730f4f937b95913f1c6';rows=json.loads(raw)
comps={r['source_component_id']:r for r in rows if r['type']=='source_component'};nets={r['subcircuit_connectivity_map_key']:r['name'] for r in rows if r['type']=='source_net'}
selected={'U_HDMI':{11,12,14,15,16,17},'J2':{51,53,99,100}}
for n in ['D_HDMI_SCL','D_HDMI_SDA','D_HDMI_HPD','D_HDMI_CEC','D_HDMI_CEC_BIAS','R_HDMI_SCL_PU','R_HDMI_SDA_PU','R_HDMI_HPD_PD','R_HDMI_CEC_PU']:selected[n]=None
ports=[]
for r in rows:
 if r['type']!='source_port':continue
 c=comps[r['source_component_id']];n=c['name']
 if n in selected and (selected[n] is None or r.get('pin_number') in selected[n]):ports.append({'ref':n,'mpn':c['manufacturer_part_number'],'pin':r.get('pin_number'),'functionHints':r.get('port_hints',[]),'net':nets.get(r.get('subcircuit_connectivity_map_key')),'sourcePort':r,'sourcePortRowSha256':sha(json.dumps(r,sort_keys=True,separators=(',',':')).encode())})
assert len(ports)==28,len(ports)
print(json.dumps({'nativeSha256':sha(raw),'ports':ports,'physicalConnectorReferences':[{k:c[k] for k in ['name','manufacturer_part_number']} for c in comps.values() if c['name'].startswith('J')],'scope':'Source-bound module boundary, not powered-off/threshold/physical qualification.'},indent=2))
