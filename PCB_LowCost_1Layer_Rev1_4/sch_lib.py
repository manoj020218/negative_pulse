"""Schematic drawing helpers (from the Rev0.3 generator).

No PCB is generated. Run in this directory; KiCad CLI validates/exports separately.
"""
from pathlib import Path
import copy
import json
import math
import re
import uuid

HERE = Path(__file__).resolve().parent
LIBDIR = Path(r'C:/Program Files/KiCad/10.0/share/kicad/symbols')
FPDIR = Path(r'C:/Program Files/KiCad/10.0/share/kicad/footprints')
PROJECT = 'JNX-NPG-1L'
ROOT = 'c5cabbb7-15b6-487e-b8bc-89ac1ca73e40'
CHILD = '41b62937-8a9f-43db-a71b-1148a38fcadb'
SHEET_ID = '91cb0edc-c5c9-4ea6-85b0-d6bf751d05ae'
G = 1.27

class Atom(str):
    pass

def parse(txt):
    toks = re.findall(r'"(?:\\.|[^"\\])*"|[()]|[^\s()]+', txt)
    stack, root = [], None
    for token in toks:
        if token == '(':
            node = []
            if stack: stack[-1].append(node)
            stack.append(node)
            if root is None: root = node
        elif token == ')': stack.pop()
        else: stack[-1].append(json.loads(token) if token.startswith('"') else Atom(token))
    assert not stack
    return root

def dump(node, indent=0):
    if isinstance(node, Atom): return str(node)
    if isinstance(node, str): return json.dumps(node, ensure_ascii=False)
    if not isinstance(node, list): return str(node)
    if not any(isinstance(n, list) for n in node): return '(' + ' '.join(dump(n) for n in node) + ')'
    head, tail = [], []
    for n in node:
        (tail if tail or isinstance(n, list) else head).append(n)
    return '(' + ' '.join(dump(n) for n in head) + ''.join('\n' + '  '*(indent+1) + dump(n, indent+1) for n in tail) + ')'

def child(node, key):
    return next((x for x in node if isinstance(x, list) and x and x[0] == key), None)

def children(node, key):
    return [x for x in node if isinstance(x, list) and x and x[0] == key]

LIB_CACHE = {}
LIBS = {}

def libsymbol(lib_id):
    if lib_id in LIBS: return LIBS[lib_id]
    lib, name = lib_id.split(':', 1)
    if lib not in LIB_CACHE:
        LIB_CACHE[lib] = parse((LIBDIR / (lib + '.kicad_sym')).read_text(encoding='utf-8'))
    src = copy.deepcopy(next(x for x in children(LIB_CACHE[lib], 'symbol') if x[1] == name))
    ext = child(src, 'extends')
    if ext:
        parent = copy.deepcopy(libsymbol(lib + ':' + ext[1]))
        parentname = ext[1]
        # Child symbols override properties while retaining the verified parent's drawing/pins.
        overrides = {p[1]:p for p in children(src, 'property')}
        parent = [x for x in parent if not (isinstance(x,list) and x and x[0]=='property' and x[1] in overrides)]
        parent += list(overrides.values())
        src = parent
        for unit in children(src, 'symbol'):
            unit[1] = name + unit[1][len(parentname):]
    src[1] = lib_id
    LIBS[lib_id] = src
    return src

def pinmap(lib_id):
    out = {}
    for unit in children(libsymbol(lib_id), 'symbol'):
        for p in children(unit, 'pin'):
            a=child(p,'at'); num=child(p,'number')[1]
            out[str(num)] = (float(a[1]), float(a[2]), int(a[3]), child(p,'name')[1])
    return out

def uid(): return str(uuid.uuid4())
def num(n): return f'{n:.4f}'.rstrip('0').rstrip('.')
def quote(t): return json.dumps(str(t), ensure_ascii=False)

FP = {
    'R':'Resistor_SMD:R_0805_2012Metric_Pad1.20x1.40mm_HandSolder',
    'C':'Capacitor_SMD:C_0805_2012Metric_Pad1.18x1.45mm_HandSolder',
    'LED':'LED_THT:LED_D3.0mm',
    'SOT23':'Package_TO_SOT_SMD:SOT-23_Handsoldering',
    'TERM2':'TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal',
    'HDR2':'Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical',
    'HDR3':'Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical',
    'SOCKET4':'Connector_PinSocket_2.54mm:PinSocket_1x04_P2.54mm_Vertical',
    'D3A':'Diode_THT:D_DO-201AD_P15.24mm_Horizontal',
    'SMA':'Diode_SMD:D_SMA',
}

PARTS = {}
EXPECTED = {}
LOCAL_FOOTPRINTS = json.loads((HERE/'local_footprints.json').read_text()) if (HERE/'local_footprints.json').exists() else {}

class Sheet:
    def __init__(self, title, root=False):
        self.root=root; self.uuid=ROOT if root else CHILD
        self.path='/'+ROOT if root else '/'+ROOT+'/'+SHEET_ID
        self.title=title; self.items=[]; self.used=set(); self.count=0
        self.junctions=set()

    def wire(self, a,b):
        if a[:2] == b[:2]: return
        assert abs(a[0]-b[0])<1e-6 or abs(a[1]-b[1])<1e-6, (a,b)
        self.items.append(f'(wire (pts (xy {num(a[0])} {num(a[1])}) (xy {num(b[0])} {num(b[1])})) (stroke (width 0) (type default)) (uuid "{uid()}"))')

    def route(self,*pts):
        for a,b in zip(pts,pts[1:]): self.wire(a,b)

    def junction(self,x,y):
        if (x,y) in self.junctions:return
        self.junctions.add((x,y))
        self.items.append(f'(junction (at {num(x)} {num(y)}) (diameter 0) (color 0 0 0 0) (uuid "{uid()}"))')

    def text(self,t,x,y,size=1.27,bold=False):
        self.items.append(f'(text {quote(t)} (at {num(x)} {num(y)} 0) (effects (font (size {size} {size}){" (bold yes)" if bold else ""}) (justify left top)) (uuid "{uid()}"))')

    def line(self,a,b,width=.25):
        self.items.append(f'(polyline (pts (xy {num(a[0])} {num(a[1])}) (xy {num(b[0])} {num(b[1])})) (stroke (width {width}) (type default)) (fill (type none)) (uuid "{uid()}"))')

    def heading(self,t,x,y,w):
        self.text(t,x,y,1.7,True); self.line((x,y+5.08),(x+w,y+5.08))

    def place(self,lib,ref,value,x,y,rot=0,fp='',notes='',dnp=False,fields=None,datasheet='',mirror=None):
        self.used.add(lib); sym=libsymbol(lib); pins=pinmap(lib)
        if not fp:
            prop=next((p for p in children(sym,'property') if p[1]=='Footprint'), None)
            fp=prop[2] if prop else ''
        if not datasheet:
            prop=next((p for p in children(sym,'property') if p[1]=='Datasheet'),None)
            datasheet=prop[2] if prop else ''
        fp=LOCAL_FOOTPRINTS.get(fp,fp)
        power=ref.startswith('#')
        if fields is None: fields=((x+3.81,y-2.54),(x+3.81,y))
        props=''
        for name,val,pos,hide in [('Reference',ref,fields[0],power),('Value',value,fields[1],power and value not in ('+5V','+12V')),('Footprint',fp,(x,y),True),('Datasheet',datasheet,(x,y),True),('Notes',notes,(x,y),True)]:
            justify = 'right' if rot in (90,180) else 'left'
            props+=f'(property {quote(name)} {quote(val)} (at {num(pos[0])} {num(pos[1])} {rot%180}) (effects (font (size 1.27 1.27)) (justify {justify}){" hide" if hide else ""}))\n'
        mirror_text=f'(mirror {mirror})' if mirror else ''
        self.items.append(f'(symbol (lib_id {quote(lib)}) (at {num(x)} {num(y)} {rot}) {mirror_text} (unit 1) (in_bom {"no" if power or ref[0]=="H" else "yes"}) (on_board {"no" if power else "yes"}) (dnp {"yes" if dnp else "no"}) (uuid "{uid()}")\n{props}'+''.join(f'(pin {quote(p)} (uuid "{uid()}"))' for p in pins)+f'(instances (project {quote(PROJECT)} (path {quote(self.path)} (reference {quote(ref)}) (unit 1)))))')
        angle=math.radians(rot); co=round(math.cos(angle));si=round(math.sin(angle))
        if mirror=='x': pins={p:(px,-py,(-a)%360,n) for p,(px,py,a,n) in pins.items()}
        elif mirror=='y': pins={p:(-px,py,(180-a)%360,n) for p,(px,py,a,n) in pins.items()}
        out={p:(round(x+px*co-py*si,4),round(y-(px*si+py*co),4),(a+rot)%360) for p,(px,py,a,_) in pins.items()}
        if not power:
            assert ref not in PARTS,ref
            PARTS[ref]={'lib':lib,'value':value,'footprint':fp,'notes':notes,'dnp':dnp,'pins':list(out)}
        return out

    def net(self,p,net,length=5.08,global_=False):
        x,y,a=p;dx,dy={0:(-1,0),180:(1,0),90:(0,1),270:(0,-1)}[a]
        end=(round(x+dx*length,4),round(y+dy*length,4))
        self.wire(p,end)
        # Local labels are horizontal even on vertical wire stubs for readability.
        just='right' if dx<0 else 'left'
        self.items.append(f'(label {quote(net)} (at {num(end[0])} {num(end[1])} 0) (effects (font (size 1.27 1.27)) (justify {just} bottom)) (uuid "{uid()}"))')
        return end

    def atnet(self,p,net,just='left'):
        self.items.append(f'(label {quote(net)} (at {num(p[0])} {num(p[1])} 0) (effects (font (size 1.27 1.27)) (justify {just} bottom)) (uuid "{uid()}"))')

    def power(self,p,net='GND',length=3.81):
        x,y,a=p; dx,dy={0:(-1,0),180:(1,0),90:(0,1),270:(0,-1)}[a]
        end=(round(x+dx*length,4),round(y+dy*length,4))
        self.wire(p,end); self.count+=1
        base=100 if self.root else 200
        self.place('power:'+net,f'#PWR{base+self.count:03}',net,*end,fields=((end[0],end[1]-6.35),(end[0]+1.27,end[1]-3.81)))
        return end

    def flag(self,x,y):
        self.count+=1; self.place('power:PWR_FLAG',f'#FLG{(100 if self.root else 200)+self.count}', 'PWR_FLAG',x,y)

    def nc(self,p):
        self.items.append(f'(no_connect (at {num(p[0])} {num(p[1])}) (uuid "{uid()}"))')

    def mapped(self,ref,pins,mapping):
        for number,net in mapping.items():EXPECTED[(ref,str(number))]=net

    def connect_labels(self,ref,pins,mapping):
        self.mapped(ref,pins,mapping)
        for n,p in pins.items():
            net=mapping.get(n)
            if net is None:self.nc(p)
            elif net in ('GND','+5V','+12V'):self.power(p,net)
            else:self.net(p,net)

    def finish(self,path):
        libs='\n'.join(dump(LIBS[k]) for k in sorted(self.used))
        body='\n'.join(self.items)
        instances=f'(sheet_instances (path "/" (page "1")))' if self.root else ''
        txt=f'''(kicad_sch (version 20250114) (generator "eeschema") (uuid "{self.uuid}")
  (paper "A3")
  (title_block (title {quote(self.title)}) (date "2026-12-27") (rev "1.4 - SAMPLE") (company "Jenix")
    (comment 1 "SAMPLE build only until T1, relay and lock pulse are measured.")
    (comment 2 "LOCK+ = GND, LOCK- = relay NO (about -44V pulse). Relay ON when PA2 is HIGH."))
  (lib_symbols {libs})
  {body}
  {instances}
)'''
        path.write_text(txt,encoding='utf-8')

def resistor(s,ref,value,x,y,rot=0,notes='',fp=None,dnp=False,fields=None):
    return s.place('Device:R',ref,value,x,y,rot,fp or FP['R'],notes,dnp,fields)
def capacitor(s,ref,value,x,y,polar=False,fp=None,notes='',dnp=False):
    return s.place('Device:C_Polarized' if polar else 'Device:C',ref,value,x,y,fp=fp or FP['C'],notes=notes,dnp=dnp)
def diode(s,ref,value,x,y,rot=0,fp=None,notes='',schottky=False,datasheet=''):
    fields=((x+3.81,y-2.54),(x+3.81,y)) if rot in (90,270) else ((x-5.08,y-8.89),(x-5.08,y-6.35))
    return s.place('Device:D_Schottky' if schottky else 'Device:D',ref,value,x,y,rot,fp or FP['SMA'],notes,fields=fields,datasheet=datasheet)

