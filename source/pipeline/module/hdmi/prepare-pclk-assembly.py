"""Build an experimental HDMI clock assembly from an exact native copper checkpoint."""
import argparse
import gzip
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

REVIEWED_LAYOUTS = {
    '31acf68e98e544b191648cff98d238b0d9df0ae00c43d79dd108e144e855a970',
    '5c037ad3fb628270da92afb574ab9f893d07e8219bc0579358f8c76e5d8d2887',
    'a8b48a856d3f9eba5f805431c724ca52fb0ef5f059da2d08c9275b31896b44b9',
    '0862c32953c65a383c30a6d2fa4b271cc86f1e242fe9d7cfb6b0c37bd3c070f0',
    '6c593b1d0e007dc21a918523b26d0077a62f732b7b0f88d0f4aeb447faf9fa55',
    '57ae18c67f41d1fb5116f5348be7389762af90d3e1764b15b48864116cc97045',
    'af855022468e16a39e6a7f1cfa4b7b2d57ea8dfbfb215b2eb9117ada953b0575',
    '43174d8d105c794f0a080b99fbb1c5e3368db092db0e827f20809ca8ec57052b',
    'c7106e9635af4ca24b23a5ca3e7dd5a98402a2e76555a93f455f45d014dce4c3',
    '1999408d62c2ff7a983024d409f642bd92de38d0bfa79fbf281bcfcd2494d168',
    '4121a0d5c6a7982b396cdfaf6dbf7c5598b8c847d858e6dc0cf3405ba9bb048e',
    '7a6b0ad2826a9003a0c292847b4cc77396616909fc3547a544e917f00fbb568b',
    '114f910738d5af9e05038683ebb3144f7982ed5aaf73f6da1007c1d7cd36e740',
}
SUBCIRCUIT = 'subcircuit_source_group_1'
PCB_GROUP = 'pcb_group_0'
PCLK = 'LCD_PCLK_HDMI'
SUPPLY = 'GPIO_IO'
GROUND = 'GND'
SUPPLY_VIA = (-5.42116418, -10.66457115)
TERMINATION_1V8 = {
    'source': (51, 'RC0201FR-0751RL', 'C163499'),
    'upper': (412, '0201WMF4120TEE', 'C423532'),
    'lower': (487, '0201WMF4870TEE', 'C423502'),
}
TERMINATIONS_3V3 = {
    'available-parts': {'source': (52.3, 'CPF0201B52R3E1', None),
                        'upper': (750, 'CPF0201B750RE1', None),
                        'lower': (511, 'CPF0201B511RE1', None)},
    'stock-stress': {'source': (49.9, 'CPF0201B49R9E1', None),
                    'upper': (634, 'CPF0201B634RE1', None),
                    'lower': (464, 'CPF0201B464RE1', None)},
    'retuned': {'source': (53.6, 'RNCF0201BTE53R6', None),
                'upper': (953, 'CPF0201B953RE1', None),
                'lower': (619, 'CPF0201B619RE1', None)},
    'initial': {'source': (52.3, 'CPF0201B52R3E1', None),
                'upper': (1020, 'ERA1AEB1021C', None),
                'lower': (619, 'ERA1AEB6190C', None)},
}

def set_value(record, kind, value, label, mpn, supplier):
    record[kind] = value
    record[f'display_{kind}'] = label
    if mpn:
        record['manufacturer_part_number'] = mpn
    else:
        record.pop('manufacturer_part_number', None)
    if supplier:
        record['supplier_part_numbers'] = {'jlcpcb': [supplier]}
    else:
        record.pop('supplier_part_numbers', None)

def set_resistor(record, part):
    value, mpn, supplier = part
    set_value(record, 'resistance', value, f'{value:g}Ω', mpn, supplier)

def switch_gpio(parts, components, voltage):
    template = dict(parts['R_GPIO_3V3'])
    assert template['manufacturer_part_number'] == 'PT0402-R-070RL'
    fitted = 'R_GPIO_1V8' if voltage == '1.8' else 'R_GPIO_3V3'
    for name in ('R_GPIO_1V8', 'R_GPIO_3V3'):
        part = parts[name]
        identity = {'name': name, 'source_component_id': part['source_component_id']}
        if name == fitted:
            part.update(template)
            part.update(identity)
        else:
            for field in ('resistance', 'display_resistance', 'supplier_part_numbers', 'are_pins_interchangeable'):
                part.pop(field, None)
            part.update(ftype='simple_chip', manufacturer_part_number='DNP')
        components[part['source_component_id']]['do_not_place'] = name != fitted

def set_connector_paste(board, parts, components):
    connectors = {components[parts[name]['source_component_id']]['pcb_component_id']:name
                  for name in ('J1','J2')}
    pads = {r['pcb_smtpad_id']:r for r in board if r['type']=='pcb_smtpad'}
    ports = {r['pcb_port_id']:r['source_port_id'] for r in board if r['type']=='pcb_port' and r.get('source_port_id')}
    pins = {r['source_port_id']:r.get('pin_number') for r in board if r['type']=='source_port'}
    reviewed = set()
    edits = []
    for record in board:
        if record['type'] != 'pcb_solder_paste' or record.get('pcb_component_id') not in connectors:
            continue
        pad = pads.get(record.get('pcb_smtpad_id'))
        if pad is None:
            continue
        pin = pins.get(ports.get(pad.get('pcb_port_id')))
        if not isinstance(pin, int) or not 1 <= pin <= 100:
            continue
        lead = (connectors[record['pcb_component_id']], pin)
        assert lead not in reviewed
        assert record['layer'] == pad['layer'] == 'bottom'
        assert (record['x'],record['y']) == (pad['x'],pad['y'])
        assert (pad['width'],pad['height']) == (.250,.660)
        assert abs(record['width']-.175)<1e-12 and abs(record['height']-.462)<1e-12
        reviewed.add(lead)
        edits.append(record)
    assert reviewed == {(name,pin) for name in ('J1','J2') for pin in range(1,101)}
    for record in edits:
        record.update(width=.224,height=.590)

def add_network(board, voltage, prototype, settings):
    nets = {r['name']: r for r in board if r['type']=='source_net'}
    clock_route = [r for r in board if r['type']=='pcb_trace' and r.get('net_name')==PCLK]
    assert len(clock_route)==3
    clock_id = clock_route[0]['source_trace_id']
    assert all(r['source_trace_id']==clock_id for r in clock_route)
    clock_link, = (r for r in board if r.get('source_trace_id')==clock_id and r['type']=='source_trace')
    old_clock_route = json.dumps(clock_route, separators=(',', ':'))
    prefix = 'pclk_termination'
    assert not any(prefix in str(r.get(r['type']+'_id', '')) for r in board)

    def add(kind, suffix, **fields):
        identifier = f'{kind}_{prefix}_{suffix}'
        board.append({'type': kind, f'{kind}_id': identifier, **fields})
        return identifier

    def attach(name, source_port, pcb_port, net, line):
        if net == PCLK:
            clock_link['connected_source_port_ids'].append(source_port)
            connection = clock_id
            key = clock_link.get('subcircuit_connectivity_map_key')
            trace = clock_id
        else:
            source_net = nets[net]
            connection = source_net['source_net_id']
            key = source_net['subcircuit_connectivity_map_key']
            trace = add('source_trace', name, connected_source_port_ids=[source_port],
                        connected_source_net_ids=[connection], subcircuit_id=SUBCIRCUIT,
                        subcircuit_connectivity_map_key=key)
        if line:
            route = [{'route_type':'wire', 'layer':'top', 'width':.10, 'x':x, 'y':y}
                     for x,y in line]
            route[0]['start_pcb_port_id'] = pcb_port
            add('pcb_trace', name, net_name=net, route=route, connection_name=connection,
                source_trace_id=trace, subcircuit_id=SUBCIRCUIT, connectsTo=[pcb_port])
        return key

    def component(name, center, courtyard, terminals, value=None, kind='simple_resistor', fitted=True):
        sx,sy = center
        cw,ch = courtyard
        src = add('source_component', name, ftype=kind if fitted else 'simple_chip',
                  name=name, source_group_id=prototype['source_group_id'])
        record = board[-1]
        if kind=='simple_resistor':
            set_resistor(record, value)
            record['are_pins_interchangeable'] = True
        elif kind=='simple_capacitor':
            set_value(record,'capacitance',1e-7,'100nF','GRM033R61E104KE14D','C76939')
            record['are_pins_interchangeable'] = True
        elif fitted:
            record.update(manufacturer_part_number='BAT24-02LS E6327', supplier_part_numbers={'jlcpcb':['C533637']})
        else:
            record['manufacturer_part_number'] = 'DNP'
        pcb = add('pcb_component',name,center={'x':sx,'y':sy},layer='top',
                  footprint_origin={'x':sx,'y':sy},width=cw,height=ch,
                  rotation=0 if name.startswith('D_') else 90, source_component_id=src,
                  do_not_place=not fitted, subcircuit_id=SUBCIRCUIT, pcb_group_id=PCB_GROUP)
        corners = [(sx-cw/2,sy-ch/2),(sx+cw/2,sy-ch/2),(sx+cw/2,sy+ch/2),(sx-cw/2,sy+ch/2)]
        add('pcb_courtyard_outline',name,pcb_component_id=pcb,layer='top',
            outline=[{'x':x,'y':y} for x,y in corners+corners[:1]],subcircuit_id=SUBCIRCUIT,pcb_group_id=PCB_GROUP)
        for index,(net, (x,y), (width,height), line) in enumerate(terminals,1):
            suffix, pin = f'{name}_{index}', f'pin{index}'
            port = add('source_port',suffix,name=pin,pin_number=index,port_hints=[pin],
                       source_component_id=src,subcircuit_id=SUBCIRCUIT)
            source_port_record = board[-1]
            tcp = add('pcb_port',suffix,x=x,y=y,layers=['top'],source_port_id=port,pcb_component_id=pcb,
                      subcircuit_id=SUBCIRCUIT,pcb_group_id=PCB_GROUP)
            pad = add('pcb_smtpad',suffix,x=x,y=y,layer='top',shape='rect',width=width,height=height,
                      pcb_component_id=pcb,pcb_port_id=tcp,port_hints=[pin],is_covered_with_solder_mask=False,
                      subcircuit_id=SUBCIRCUIT,pcb_group_id=PCB_GROUP)
            paste_width,paste_height = (.19,.27) if name.startswith('D_') else (width*.70,height*.70)
            if fitted:
                add('pcb_solder_paste',suffix,x=x,y=y,layer='top',shape='rect',width=paste_width,height=paste_height,
                    pcb_component_id=pcb,pcb_smtpad_id=pad,subcircuit_id=SUBCIRCUIT,pcb_group_id=PCB_GROUP)
            key = attach(suffix,port,tcp,net,line)
            if key:
                source_port_record['subcircuit_connectivity_map_key'] = key

    resistor_land = (.30,.25)
    upper_sig, upper_rail = (-5.6,-11.47), (-5.6,-11.03)
    component('R_PCLK_TERM_UP',(-5.6,-11.25),(.60,.90),[
        (PCLK,upper_sig,resistor_land,[upper_sig,(-5.55,-11.52)]),
        (SUPPLY,upper_rail,resistor_land,[upper_rail,SUPPLY_VIA]),
    ],settings['upper'])
    lower_sig, lower_gnd = (-6.30,-12.33),(-6.30,-12.77)
    component('R_PCLK_TERM_DN',(-6.30,-12.55),(.60,.90),[
        (PCLK,lower_sig,resistor_land,[lower_sig,(-6.33,-12.3)]),
        (GROUND,lower_gnd,resistor_land,[lower_gnd,(-6.4,-12.8416)]),
    ],settings['lower'])
    supply_pad, ground_pad = (-6.32116418,-10.29457115),(-6.32116418,-10.73457115)
    component('C_PCLK_TERM_BYP',(-6.32116418,-10.51457115),(.70,.95),[
        (SUPPLY,supply_pad,resistor_land,[supply_pad,(-6.27159303,-10.245),(-5.72,-10.245),
                                        (-5.42116418,-10.54383582),SUPPLY_VIA]),
        (GROUND,ground_pad,resistor_land,[ground_pad,(-5.9916,-11.06413533),(-5.9916,-11.45)]),
    ],kind='simple_capacitor')
    clamp_a, clamp_k = (-10.4475,-13.325),(-10.8525,-13.325)
    component('D_PCLK_CLAMP',(-10.65,-13.325),(1.,.65),[
        (PCLK,clamp_k,(.25,.32),None),
        (GROUND,clamp_a,(.25,.32),[clamp_a,(-9.8,-14.25)]),
    ],kind='simple_diode',fitted=voltage=='3.3')
    assert json.dumps(clock_route, separators=(',', ':'))==old_clock_route

def main():
    if not __debug__:
        raise SystemExit('Run without Python optimization so the geometry guards stay enabled')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('native',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--voltage', choices=('1.8', '3.3'), required=True)
    parser.add_argument('--termination-3v3', choices=TERMINATIONS_3V3,
                        help='Choose the 3.3 V termination (default: available-parts)')
    args = parser.parse_args()
    if args.voltage == '3.3':
        settings = TERMINATIONS_3V3[args.termination_3v3 or 'available-parts']
    else:
        if args.termination_3v3 is not None:
            parser.error('--termination-3v3 requires --voltage 3.3')
        settings = TERMINATION_1V8
    with gzip.open(args.native,'rb') as source:
        original = source.read()
    original_sha = sha256(original).hexdigest()
    if original_sha not in REVIEWED_LAYOUTS:
        parser.error(f'unreviewed native geometry {original_sha}')
    board = json.loads(original)
    del original
    parts = {r['name']:r for r in board if r['type']=='source_component'}
    components = {r['source_component_id']:r for r in board if r['type']=='pcb_component'}
    assert parts['R_LCD_PCLK_SRC']['resistance']==33
    set_resistor(parts['R_LCD_PCLK_SRC'],settings['source'])
    for name, option in {
        'R_LCD_TERM8':(180,'RC0201FR-07180RL','C138168'),
        'R_LCD_TERM10':(180,'RC0201FR-07180RL','C138168'),
        'R_LCD_TERM12_TRIAL':(196,'ERA1AEB1960C',None),
    }.items():
        assert parts[name]['resistance']==240
        set_resistor(parts[name],option)
    for name,value,mpn,sku in (
        ('C_LCD_RC9',20,'0402CG200J500NT','C1554'),
        ('C_LCD_RC11',18,'VJ0402A180JXXCW1BC',None),
        ('C_SYSBOOT13_DAMP',27,'0402CG270J500NT','C1557'),
    ):
        set_value(parts[name],'capacitance',value*1e-12,f'{value}pF',mpn,sku)
    switch_gpio(parts,components,args.voltage)
    set_connector_paste(board,parts,components)
    add_network(board,args.voltage,parts['R_LCD_PCLK_SRC'],settings)
    result = json.dumps(board,separators=(',', ':')).encode()
    with TemporaryDirectory(dir=args.output.parent) as folder:
        staged = Path(folder) / args.output.name
        with gzip.GzipFile(filename=str(staged),mode='wb',compresslevel=3,mtime=0) as target:
            target.write(result)
        staged.replace(args.output)
    print(json.dumps({'voltage':args.voltage,'predecessorSha256':original_sha,
                      'circuitSha256':sha256(result).hexdigest(),'status':'engineering trial'}))

if __name__=='__main__':
    main()
