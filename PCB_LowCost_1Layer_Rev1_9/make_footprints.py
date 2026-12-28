"""Single-sided footprints: THT pads on B.Cu + B.Mask only, larger pads for peel strength. Run with KiCad python."""
import pcbnew as p, sys
from pathlib import Path
H=Path(__file__).resolve().parent; L='C:/Program Files/KiCad/10.0/share/kicad/footprints/'
T={ # source : {pad or '*': (sx,sy)}   None keeps the library size
"Relay_THT/Relay_SPDT_SANYOU_SRD_Series_Form_C":{'*':(3.2,3.2),'2':(2.8,2.8),'5':(2.8,2.8)},
"TerminalBlock_Phoenix/TerminalBlock_Phoenix_MKDS-1,5-6-5.08_1x06_P5.08mm_Horizontal":{'*':(3.0,3.4)},
"Button_Switch_THT/SW_PUSH_6mm_H5mm":{'*':(2.1,2.1)},
"LED_THT/LED_D3.0mm":{'*':(1.8,2.4)},
"Capacitor_THT/CP_Radial_D18.0mm_P7.50mm":{'*':(3.2,3.2)},
"Capacitor_THT/CP_Radial_D5.0mm_P2.00mm":{'*':(1.5,2.2)},
"Package_DIP/DIP-4_W7.62mm":{'*':(2.4,1.7)},
"Package_TO_SOT_THT/TO-92_Inline_Wide":{'*':(1.8,2.4)},
"Resistor_THT/R_Axial_DIN0516_L15.5mm_D5.0mm_P20.32mm_Horizontal":{'*':(3.0,3.0)},
"Connector_Molex/Molex_KK-254_AE-6410-03A_1x03_P2.54mm_Vertical":{'*':(1.8,2.6)},
"Connector_PinHeader_2.54mm/PinHeader_1x02_P2.54mm_Vertical":{'*':(2.4,1.8)},
"Connector_PinHeader_2.54mm/PinHeader_1x03_P2.54mm_Vertical":{'*':(2.4,1.8)},
"Connector_PinHeader_2.54mm/PinHeader_1x04_P2.54mm_Vertical":{'*':(2.4,1.8)},
}
for s,z in T.items():
    a,b=s.split('/'); f=p.FootprintLoad(L+a+'.pretty',b); assert f,s
    ls=p.LSET(); ls.AddLayer(p.B_Cu); ls.AddLayer(p.B_Mask)
    for d in f.Pads():
        q=z.get(d.GetNumber(),z['*']); d.SetSize(p.VECTOR2I(p.FromMM(q[0]),p.FromMM(q[1])))
        d.SetShape(p.PAD_SHAPE_CIRCLE if q[0]==q[1] else p.PAD_SHAPE_OVAL); d.SetLayerSet(ls)
    if 'TerminalBlock' in b:   # 1.5 mm holes take 5.00 and 5.08 mm pitch blocks
        for d in f.Pads(): d.SetDrillSize(p.VECTOR2I(p.FromMM(1.5),p.FromMM(1.5)))
    if b.startswith('SW_PUSH'):  # extra centre pair for 2-leg buttons, 5.00 / 5.08 mm pitch
        for n,y in (('1',-.27),('2',4.77)):
            d=p.PAD(next(q for q in f.Pads() if q.GetNumber()==n)); d.SetPosition(p.VECTOR2I(p.FromMM(3.25),p.FromMM(y))); d.SetDrillSize(p.VECTOR2I(p.FromMM(1.2),p.FromMM(1.2))); f.Add(d)
    f.SetFPID(p.LIB_ID('Jenix_1L',b)); p.FootprintSave(str(H/'Jenix_1L.pretty'),f)
print(len(T),'footprints')
# KiCad always reads through-hole pads as *.Cu; store them that way so DRC matches. Only B.Cu is ever plotted.
for f in (H/'Jenix_1L.pretty').glob('*.kicad_mod'):
    s=f.read_text(encoding='utf-8'); f.write_text(s.replace('(layers "B.Cu" "B.Mask")','(layers "*.Cu" "B.Mask")'),encoding='utf-8')
# learn button: courtyard trimmed to body and pads
q=H/'Jenix_1L.pretty/SW_PUSH_6mm_H5mm.kicad_mod'; s=q.read_text(encoding='utf-8'); import re
s=re.sub(r'\n\t\(fp_(line|rect|poly)\n(?:(?!\n\t\)).)*?F\.CrtYd.*?\n\t\)','',s,flags=re.S)
i=s.index('\n\t(pad '); s=s[:i]+'\n\t(fp_rect (start -1.06 -1.4) (end 7.56 5.9) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd"))'+s[i:]; q.write_text(s,encoding='utf-8')
print('courtyard shapes',s.count('F.CrtYd'),'silk',s.count('F.SilkS'),'pads',s.count('(pad '))
