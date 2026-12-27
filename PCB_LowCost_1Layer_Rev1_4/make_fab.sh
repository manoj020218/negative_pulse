#!/bin/bash
# bash make_fab.sh <workdir>: production files from the checked board (stops on any DRC error or open net)
K="/c/Program Files/KiCad/10.0/bin"; N=JNX-NPG-1L; H="$PWD"; O="$1"; R=JNX-NPG-1L_rev1.4
python - "$O/drc.json" <<'P' || exit 1
import json,sys; d=json.load(open(sys.argv[1],encoding='utf-8')); e=[x for x in d['violations'] if x['severity']=='error']
print('errors',len(e),'open',len(d['unconnected_items']),'parity',len(d['schematic_parity'])); sys.exit(bool(e or d['unconnected_items'] or d['schematic_parity']))
P
cp "$O/$N.kicad_pcb" "$O/$N.kicad_pro" .; cp "$O/drc.json" DRC_Report.json; mkdir -p fab "$O/g"; rm -f "$O/g"/*
export KICAD_CONFIG_HOME="$O/cfg"; cd "$O"; C="$K/kicad-cli.exe"; F="$N.kicad_pcb"
timeout 50 "$C" pcb export gerbers -l B.Cu,B.Mask,F.SilkS,B.SilkS,Edge.Cuts --no-protel-ext --subtract-soldermask -o g/ $F >/dev/null 2>&1 &
timeout 50 "$C" pcb export drill -o g/ $F >/dev/null 2>&1 &
timeout 50 "$C" pcb export pos --format csv --units mm --side back --smd-only --exclude-dnp -o "$H/fab/${R}_SMT_placement_bottom.csv" $F >/dev/null 2>&1 &
timeout 50 "$C" pcb export pdf --mode-single --drill-shape-opt 2 -l F.SilkS,F.Fab,Edge.Cuts -o "$H/fab/${R}_assembly_top.pdf" $F >/dev/null 2>&1 &
timeout 50 "$C" pcb export pdf --mode-single --mirror --drill-shape-opt 2 -l B.Cu,B.SilkS,B.Fab,Edge.Cuts -o "$H/fab/${R}_assembly_bottom.pdf" $F >/dev/null 2>&1 &
wait; rm -f g/*.gbrjob
python - g "$R" "$H/fab" <<'P'
import sys,re,zipfile; from pathlib import Path
g,R,o=Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3])
d=next(g.glob('*.drl')); s=d.read_text(); s=re.sub(r'FileFunction,(Mixed)?Plat(ing|ed),1,2(,PTH)?','FileFunction,NonPlated,1,2,NPTH',s); s=re.sub(r'TA\.AperFunction,Plated,PTH','TA.AperFunction,NonPlated,NPTH',s)
s=s.replace('M48\n','M48\n; SINGLE SIDED BOARD - ALL HOLES NON-PLATED (NPTH)\n',1); d.unlink(); (g/f'{R}_ALL_HOLES_NPTH.drl').write_text(s)
for f in g.glob('*.gbr'):
    f.write_text(f.read_text().replace('Copper,L2,Bot','Copper,L1,Bot')); f.rename(g/f.name.replace('JNX-NPG-1L-',R+'_'))
(g/'READ_ME_FAB.txt').write_text('JNX-NPG-1L rev 1.4 - 70 x 64 mm, 1.6 mm, SINGLE SIDED, copper on BOTTOM only, 1 oz (35 um).\nNO top copper. ALL holes NON-PLATED (NPTH). Solder mask bottom only. White legend top; bottom legend optional.\nMinimum track 0.5 mm, minimum gap 0.4 mm. Material CEM-1 (FR-4 also accepted). Do not use FR-1.\n')
with zipfile.ZipFile(o/f'{R}_GERBERS.zip','w',zipfile.ZIP_DEFLATED) as z:
    for f in sorted(g.iterdir()): z.write(f,f.name)
print([f.name for f in sorted(g.iterdir())])
P
cd "$H"; "$K/python.exe" verify.py $N.kicad_pcb "$O/g/${R}_ALL_HOLES_NPTH.drl" | tee VERIFY.txt
