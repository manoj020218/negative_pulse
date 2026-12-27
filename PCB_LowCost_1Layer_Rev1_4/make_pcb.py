"""KiCad python make_pcb.py base|final <workdir>: base writes geom.json for route.py, final adds routes + pours."""
import pcbnew as p, sys, json
from pathlib import Path
from xml.etree import ElementTree as ET
from board_data import *
HERE=Path(__file__).resolve().parent; mode,O=sys.argv[1],Path(sys.argv[2]); LIB='C:/Program Files/KiCad/10.0/share/kicad/footprints/'
X0,Y0=100,60
v=lambda x,y:p.VECTOR2I(p.FromMM(x+X0),p.FromMM(y+Y0)); mm=p.ToMM
b=p.BOARD(); ds=b.GetDesignSettings(); ds.m_MinClearance=p.FromMM(.4); ds.m_CopperEdgeClearance=p.FromMM(.5); ds.m_TrackMinWidth=p.FromMM(.4)
r=ET.parse(HERE/'JNX-NPG-1L.xml').getroot(); nets={}; pn={}; full={}
for n in r.findall('nets/net'):
    nm=n.get('name'); i=p.NETINFO_ITEM(b,nm); b.Add(i); nets[nm]=i; full[nm.lstrip('/')]=nm
    for q in n.findall('node'): pn[q.get('ref'),q.get('pin')]=nm
root=ET.parse(HERE/'JNX-NPG-1L.xml').getroot()
def text(t,x,y,s=1,layer=p.F_SilkS,j=None,a=0,w=None):
    q=p.PCB_TEXT(b); q.SetText(t); q.SetPosition(v(x,y)); q.SetTextSize(p.VECTOR2I(p.FromMM(s),p.FromMM(s))); q.SetTextThickness(p.FromMM(w or s*.15)); q.SetLayer(layer); q.SetMirrored(layer==p.B_SilkS)
    q.SetTextAngle(p.EDA_ANGLE(a,p.DEGREES_T)); b.Add(q); return q
def line(a,c,layer,w=.1):
    q=p.PCB_SHAPE(b); q.SetShape(p.SHAPE_T_SEGMENT); q.SetStart(v(*a)); q.SetEnd(v(*c)); q.SetLayer(layer); q.SetWidth(p.FromMM(w)); b.Add(q)
pads=[]; hole=iter(HOLES)
import re
REFPOS=json.loads((HERE/'refpos.json').read_text()) if (HERE/'refpos.json').exists() else {}
SOLID={('U2','2'),('D6','1'),('J4','2'),('SW1','2'),('U3','3'),('D7','1'),('J3','1'),('J1','2'),('U1','2'),('C1','2'),('C5','1'),('J2','6'),('D2','1'),('R3','1'),('R4','1')}
for c in root.findall('components/comp'):
    ref=c.get('ref'); lib,name=c.findtext('footprint').split(':')
    f=p.FootprintLoad(str(HERE/'Jenix_1L.pretty') if lib=='Jenix_1L' else LIB+lib+'.pretty',name); assert f,name
    f.SetFPID(p.LIB_ID(lib,name)); f.SetReference(ref); f.SetValue(c.findtext('value')); b.Add(f)
    f.SetPath(p.KIID_PATH('/'+c.findtext('tstamps')))
    f.GetField(p.FIELD_T_DATASHEET).SetText(c.findtext('datasheet') or '')
    for it in c.findall('fields/field'):
        if it.get('name') in ('Footprint','Datasheet','Reference','Value'): continue
        q=p.PCB_FIELD(f,p.FIELD_T_USER,it.get('name')); q.SetText(it.text or ''); q.SetVisible(False); f.Add(q)
    if c.find("property[@name='dnp']") is not None: f.SetAttributes(f.GetAttributes()|p.FP_DNP)
    f.Value().SetVisible(False)
    if ref[0]=='H': x,y=next(hole); f.SetPosition(v(x,y)); f.Reference().SetVisible(False); continue
    smd=not any(d.GetDrillSize().x for d in f.Pads())
    if smd: f.Flip(p.VECTOR2I(0,0),p.FLIP_DIRECTION_LEFT_RIGHT)
    x,y,a=PLACE[ref]; f.SetOrientationDegrees(a); f.SetPosition(v(x,y))
    if ref in('SW1',): f.SetDuplicatePadNumbersAreJumpers(True)
    R=f.Reference(); R.SetTextSize(p.VECTOR2I(p.FromMM(.8),p.FromMM(.8))); R.SetTextThickness(p.FromMM(.13)); R.SetTextAngle(p.EDA_ANGLE(0,p.DEGREES_T)); R.SetKeepUpright(False)
    if not smd: R.SetTextAngle(p.EDA_ANGLE(180,p.DEGREES_T))
    if ref in ('J2','JP1','D6','D7'): R.SetVisible(False)
    if ref in REFPOS: R.SetPosition(v(*REFPOS[ref]))
    for d in f.Pads():
        net=pn.get((ref,d.GetNumber()),''); 
        if net: d.SetNet(nets[net])
        if (ref,d.GetNumber()) in SOLID: d.SetLocalZoneConnection(p.ZONE_CONNECTION_FULL)
        bb=d.GetBoundingBox(); q=d.GetPosition()
        pads.append(dict(ref=ref,pin=d.GetNumber(),net=net.lstrip('/'),x=mm(q.x)-X0,y=mm(q.y)-Y0,box=[mm(bb.GetLeft())-X0,mm(bb.GetTop())-Y0,mm(bb.GetRight())-X0,mm(bb.GetBottom())-Y0],th=bool(d.GetDrillSize().x)))
if mode=='base':
    (O/'geom.json').write_text(json.dumps(pads))
    for q in pads:
        if q['ref'] in ('U2','Q1','D1','D2','D3','D4','R3','U3','J1','J3','U1','K1'): print(q['ref'],q['pin'],q['net'],round(q['x'],1),round(q['y'],1))
    raise SystemExit
def corner(x,y,r=2): pass
for a,c in [((0,0),(W,0)),((W,0),(W,H)),((W,H),(0,H)),((0,H),(0,0))]: line(a,c,p.Edge_Cuts,.05)
for t in json.loads((O/'routes.json').read_text()):
    for a,c in zip(t['pts'],t['pts'][1:]):
        q=p.PCB_TRACK(b); q.SetStart(v(*a)); q.SetEnd(v(*c)); q.SetWidth(p.FromMM(t['w'])); q.SetLayer(p.B_Cu); q.SetNet(nets[full[t['net']]]); b.Add(q)
def zone(net,pts,pri,clr,solid):
    z=p.ZONE(b); z.SetLayer(p.B_Cu); z.SetNet(nets[full[net]]); o=z.Outline(); o.NewOutline()
    for x,y in pts: o.Append(v(x,y))
    z.SetAssignedPriority(pri); z.SetLocalClearance(p.FromMM(clr)); z.SetMinThickness(p.FromMM(.4)); z.SetThermalReliefGap(p.FromMM(.4)); z.SetThermalReliefSpokeWidth(p.FromMM(.8))
    z.SetPadConnection(p.ZONE_CONNECTION_FULL if solid else p.ZONE_CONNECTION_THERMAL); z.SetIslandRemovalMode(p.ISLAND_REMOVAL_MODE_ALWAYS); z.SetZoneName(net); b.Add(z); return z
for n,pt in P.items(): zone(n,pt,2,.8,True)
zone('GND',[(.5,.5),(W-.5,.5),(W-.5,H-.5),(.5,H-.5)],0,.45,False)
# legend is turned 180 deg: it reads from the wire-entry side. That side is the top edge here, so larger y = higher line for the reader
_t=text
def text(s,x,y,z=1,**k): return _t(s,x,y,z,a=180,**k)
J=43.2; q=5.08
for i,(s,g) in enumerate((('CTR+','4-12V'),('CTR-','VDP GND'),('S2','EXIT'),('S1','SWITCH'),('L2','DOOR'),('L1','LOCK'))):
    text(s,J-q*i,4.45,1.1); text(g,J-q*i,2.8,.8)
for x in (J-1.5*q,J-3.5*q): line((x,3.7),(x,5.4),p.F_SilkS,.15)
text('NEGATIVE PULSE VDP: USE S2 AND S1',30.5,1.25,.8)
_t('RF LEARN',56.1,9.6,.8,a=90)
text('PWR',48.4,19.1,.8); text('STATUS',53.1,19.1,.8)
text('T1',28.5,54.4,.9); text('GND',31.1,54.4,.8); text('12V',33.8,54.4,.9)
text('SWIO',50.4,38.2,.8); text('GND',53.3,38.2,.8); text('5V',55.9,38.2,.8)
text('RF 433',61.0,29.6,.8); text('GND',62.0,27.0,.8); text('VDD',61.8,34.7,.8)
text('JENIX  JNX-NPG-1L  rev 1.4',49.2,62.4,1)
# free position search for the reference texts
def bx(i): z=i.GetBoundingBox(); return [mm(z.GetLeft())-X0,mm(z.GetTop())-Y0,mm(z.GetRight())-X0,mm(z.GetBottom())-Y0]
hit=lambda a,c,g=.17: a[0]<c[2]+g and a[2]>c[0]-g and a[1]<c[3]+g and a[3]>c[1]-g
for L in (p.F_SilkS,p.B_SilkS):
    M=p.B_Mask; ob=[]
    for f in b.GetFootprints():
        ob+=[bx(g) for g in f.GraphicalItems() if g.GetLayer()==L and f.GetReference() not in ('K1','C5','R2')]
        ob+=[bx(d) for d in f.Pads()] if L==p.B_SilkS else [bx(d) for d in f.Pads() if d.GetDrillSize().x]
    ob+=[bx(g) for g in b.GetDrawings() if g.GetLayer()==L]
    for f in b.GetFootprints():
        R=f.Reference()
        if R.GetLayer()!=L or not R.IsVisible(): continue
        c=f.GetBoundingBox(False); cx,cy=mm(c.GetCenter().x)-X0,mm(c.GetCenter().y)-Y0; hw,hh=mm(c.GetWidth())/2,mm(c.GetHeight())/2
        if f.GetReference() in REFPOS: cand=[REFPOS[f.GetReference()]]
        else: cand=sorted([(cx+dx*.3,cy+dy*.3) for dx in range(-22,23) for dy in range(-22,23)],key=lambda q:abs(q[0]-cx)/ (hw+1)+abs(q[1]-cy)/(hh+1))
        for x,y in cand:
            R.SetPosition(v(x,y)); z=bx(R)
            if z[0]>.4 and z[2]<W-.4 and z[1]>.4 and z[3]<H-.4 and not any(hit(z,o) for o in ob): break
        else: print('label',f.GetReference(),'needs a look')
        ob.append(bx(R))
F=str(O/'JNX-NPG-1L.kicad_pcb'); p.SaveBoard(F,b)
b2=p.LoadBoard(F); b2.BuildConnectivity(); p.ZONE_FILLER(b2).Fill(b2.Zones()); p.SaveBoard(F,b2)
s=Path(F).read_text(encoding='utf-8'); Path(F).write_text(s.replace('"*.Cu" "B.Mask"','"B.Cu" "B.Mask"'),encoding='utf-8'); print('saved',flush=True)
