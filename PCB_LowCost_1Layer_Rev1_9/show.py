"""python show.py <workdir> <png>: quick picture of pads, zones, routes (top view)"""
import json,sys; from pathlib import Path; import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; from board_data import *
O=Path(sys.argv[1]); f,a=plt.subplots(figsize=(15,11.6)); g=json.loads((O/'geom.json').read_text()); cols={}
C=lambda n: 'lightgrey' if n in('GND','') or n.startswith('unc') else cols.setdefault(n,plt.cm.tab20(len(cols)%20))
for n,pt in P.items(): a.fill(*zip(*pt),color=C(n),alpha=.4)
for t in json.loads((O/'routes.json').read_text()): a.plot(*zip(*t['pts']),color=C(t['net']),lw=t['w']*14.5,solid_capstyle='round',alpha=.8)
for q in g:
    B=q['box']; a.fill([B[0],B[2],B[2],B[0]],[B[1],B[1],B[3],B[3]],color=C(q['net']),ec='k'); a.text((B[0]+B[2])/2,(B[1]+B[3])/2,q['ref']+'.'+q['pin']+'\n'+q['net'][:8],fontsize=6,ha='center',va='center')
for x,y in HOLES: a.add_patch(plt.Circle((x,y),1.6,color='k'))
a.set_xlim(0,W); a.set_ylim(H,0); a.set_aspect('equal'); f.tight_layout(); f.savefig(sys.argv[2],dpi=85)
