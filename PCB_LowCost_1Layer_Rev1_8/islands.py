"""KiCad python islands.py <pcb>: ground pour pieces and which GND pads each one touches"""
import pcbnew as p,sys
b=p.LoadBoard(sys.argv[1]); 
for z in b.Zones():
    f=z.GetFilledPolysList(p.B_Cu)
    if z.GetNetname()!='GND': print(z.GetNetname(),f.OutlineCount(),'piece'); continue
    for i in range(f.OutlineCount()):
        o=p.SHAPE_POLY_SET(f.Outline(i)); bb=o.BBox(); hits=[]
        for fp in b.GetFootprints():
            for d in fp.Pads():
                if d.GetNetname()=='GND' and d.IsOnLayer(p.B_Cu):
                    e=p.SHAPE_POLY_SET(); d.TransformShapeToPolygon(e,p.B_Cu,1000,5000,p.ERROR_INSIDE); e.BooleanIntersection(o)
                    if e.Area()>0: hits.append(fp.GetReference()+'.'+d.GetNumber())
        print('GND piece',i,'area mm2',round(o.Area()/1e12,1),[round(p.ToMM(q)-s,1) for q,s in((bb.GetLeft(),100),(bb.GetTop(),60),(bb.GetRight(),100),(bb.GetBottom(),60))],hits)
