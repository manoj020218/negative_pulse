"""KiCad python verify.py <pcb> <drill file>: board pads against the schematic intent, layers, drill count. Independent of DRC."""
import pcbnew as p,json,sys,re
from pathlib import Path
b=p.LoadBoard(sys.argv[1]); e=json.loads((Path(__file__).parent/'expected_connections.json').read_text()); bad=[]; seen=set(); holes=0
for f in b.GetFootprints():
    for d in f.Pads():
        holes+=d.GetDrillSize().x>0
        if f.GetReference()[0]=='H': continue
        k=f.GetReference()+'.'+d.GetNumber(); seen.add(k); n=d.GetNetname().lstrip('/'); w=e[k] if k in e else 'MISSING'
        if n!=w and not(w is None and n.startswith('unconn')): bad.append((k,n,w))
bad+=[('not on board',k) for k in e if k not in seen]
top=[t for t in b.GetTracks() if t.GetLayer()!=p.B_Cu or t.GetClass()=='PCB_VIA']+[z for z in b.Zones() if not z.IsOnLayer(p.B_Cu)]
s=open(sys.argv[2]).read(); dr=len(re.findall(r'^X[-\d.]+Y[-\d.]+$',s,re.M))
print('pins',len(seen),'mismatches',bad,'| top tracks/vias',len(top),'| holes board',holes,'drill file',dr,'| "Plated" left in drill:',len(re.findall(r'(?<!Non)Plated',s)))
print('PASS' if not bad and not top and holes==dr and not re.search(r'(?<!Non)Plated',s) else 'FAIL')
