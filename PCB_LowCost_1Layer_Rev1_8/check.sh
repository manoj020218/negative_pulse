#!/bin/bash
# bash check.sh <workdir>: build the board, then DRC + schematic parity, renders and copper picture in parallel
K="/c/Program Files/KiCad/10.0/bin"; N=JNX-NPG-1L; O="$1"
timeout 40 "$K/python.exe" make_pcb.py final "$O" || exit 1
cp $N.kicad_sch fp-lib-table "$O/"; [ -f "$O/$N.kicad_pro" ] || cp $N.kicad_pro "$O/"; rm -rf "$O/Jenix_1L.pretty"; cp -r Jenix_1L.pretty "$O/"; python kicad_config.py "$O/cfg"
export KICAD_CONFIG_HOME="$O/cfg" KICAD10_3DMODEL_DIR="C:/Program Files/KiCad/10.0/share/kicad/3dmodels"; cd "$O"; rm -f drc.json top.png bot.png cu.svg
timeout 50 "$K/kicad-cli.exe" pcb drc --severity-all --schematic-parity --format json -o drc.json $N.kicad_pcb >drc.log 2>&1 &
(timeout 50 "$K/kicad-cli.exe" pcb render --side top --rotate "-35,0,0" --quality basic -w 1400 --height 1000 -o top.png $N.kicad_pcb >r1.log 2>&1; timeout 50 "$K/kicad-cli.exe" pcb render --side bottom --quality basic -w 1400 --height 1000 -o bot.png $N.kicad_pcb >r2.log 2>&1) &
(timeout 50 "$K/kicad-cli.exe" pcb export pdf --mode-single --drill-shape-opt 2 -l B.Cu,Edge.Cuts,F.SilkS,F.Fab -o cu.pdf $N.kicad_pcb >/dev/null 2>&1; python -W ignore -c "
import pymupdf as f
d=f.open('cu.pdf')[0];d.get_pixmap(dpi=230,clip=f.Rect(97*72/25.4,57*72/25.4,173*72/25.4,127*72/25.4)).save('cu.png')") &
wait
python - <<'P'
import json,collections
d=json.load(open('drc.json',encoding='utf-8'))
for k in('violations','unconnected_items','schematic_parity'):
    v=d.get(k,[]); print(k,len(v),dict(collections.Counter(x['severity'][0]+':'+x['type'] for x in v)))
    for x in v[:14]: print('  ',x['type'],x['description'][-70:],[(i['description'][:45],round(i['pos']['x']-100,1),round(i['pos']['y']-60,1)) for i in x['items'][:2]])
P
