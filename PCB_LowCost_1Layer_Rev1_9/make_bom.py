"""Assembler BOM (house format) from the netlist: python make_bom.py"""
import csv,re
from pathlib import Path
from xml.etree import ElementTree as ET
H=Path(__file__).resolve().parent; EX,SP,GN='EXACT PART','SPEC MUST MATCH','GENERIC'
N={'U1':(SP,'5 V 100 mA regulator TO-92, pins 1 OUT / 2 GND / 3 IN, 30 V input.','L78L05ACZ / UTC 78L05'),
'U2':(EX,'RISC-V MCU SOP-8. Supplied blank, Jenix flashes it.','WCH CH32V003J4M6'),
'U3':(SP,'Optocoupler DIP-4, CTR rank C (200 % or more).','PC817C / EL817C / LTV-817C'),
'Q1':(SP,'NPN SOT-23, pin 1 B / 2 E / 3 C, 500 mA.','S8050 (J3Y) / BC817-40'),
'K1':(SP,'Relay 12 V coil 400 R, SPDT sealed. Same part the owner tested.','Songle SRD-12VDC-SL-C'),
'C5':(SP,'1000 uF 63 V 105 C, 7.5 mm pitch, body 16 or 18 mm. POSITIVE goes to the + mark (GND net). Do NOT fit 50 V or lower.','Low-ESR 105 C type'),
'C1':(GN,'47 uF 25 V electrolytic, 5 mm body, 2 mm pitch.',''),
'R2':(SP,'22 R 2 W flameproof metal oxide or wirewound, 20 mm lead pitch. Lift 2 mm off the board. No carbon film.',''),
'D1':(SP,'Fast diode SMAF 1 A 1000 V, band as printed (D1 band to T1). US1MF is a faster drop-in. M7 / 1N4007 must NOT be used here.','RS1MF'),
'D2':(SP,'DO NOT FIT for now (owner). Optional lock freewheel diode, SMA, band as printed.','M7'),
'D3':(SP,'Fast diode SMAF 1 A 1000 V, band as printed (D1 band to T1). US1MF is a faster drop-in. M7 / 1N4007 must NOT be used here.','RS1MF'),'D4':(SP,'Fast diode SMAF 1 A 1000 V, band as printed (D1 band to T1). US1MF is a faster drop-in. M7 / 1N4007 must NOT be used here.','RS1MF'),
'D5':(SP,'5.1 V zener SOD-123, band as printed.','BZT52C5V1'),
'D6':(GN,'LED 3 mm GREEN diffused, same part for PWR and STATUS. Flat side = cathode.',''),'D7':(GN,'LED 3 mm GREEN diffused, same part for PWR and STATUS. Flat side = cathode.',''),
'SW1':(GN,'Tactile switch 6x6 mm through-hole, actuator height to suit enclosure (5 mm drawn).',''),
'J1':(SP,'3-pin 2.54 mm polarised header.','KF2510-3A / KK-254'),
'J2':(SP,'5.08 mm screw terminal, 2 pieces of 3-way side by side (5.00 mm pitch also fits). Wire entry faces the board edge. Buy 2 pcs per board.','KF301-5.08-3P / KF128-5.08-3P'),
'J3':(GN,'433 MHz receiver module, soldered direct or on a 1x4 socket. Match GND and VDD print.','IPS300 / RXB type, 4 pin'),
'J4':(GN,'DO NOT FIT. Programming pads only.',''),
'C3':(SP,'10 uF 16 V 0805 X5R / X7R.',''),'C6':(SP,'10 uF 16 V 0805 X5R / X7R.',''),'C4':(GN,'100 nF 50 V X7R, 1206 (a track runs under C4, do not change size).',''),'C2':(GN,'100 nF 50 V X7R, 1206 (a track runs under C4, do not change size).',''),'C7':(GN,'100 nF 50 V X7R, 1206 (a track runs under C4, do not change size).','')}
g={}
for c in ET.parse(H/'JNX-NPG-1L.xml').getroot().findall('components/comp'):
    r,v,f=c.get('ref'),c.findtext('value'),c.findtext('footprint').split(':')[1]
    if r[0]=='H': continue
    n=N.get(r) or (GN,'5 % or 1 %, '+('1206 0.25 W. Tracks run under the 1206 parts, do not change size.' if '1206' in f else '0805.'),'')
    g.setdefault((v,f,n),[]).append(r)
k=lambda r:(re.match('[A-Z]+',r)[0],int(re.search(r'\d+',r)[0])); smd=lambda f:any(x in f for x in('0805','1206','SMA','SOD','SOT-23','SOIC'))
rows=sorted(g.items(),key=lambda q:(not smd(q[0][1]),k(q[1][0]))); (H/'fab').mkdir(exist_ok=True); tot={True:0,False:0}
with open(H/'fab/JNX-NPG-1L_rev1.9_BOM.csv','w',newline='',encoding='utf-8-sig') as fo:
    w=csv.writer(fo); w.writerow(['Item','Designators','Qty','Value','Package','Mount','Part rule','Spec / note for the assembler','Example part','Fit'])
    for i,((v,f,n),r) in enumerate(rows,1):
        r.sort(key=k); d=r[0] in('J4','D2'); tot[smd(f)]+=0 if d else len(r)
        w.writerow([i,', '.join(r),len(r),v,f,'SMT bottom' if smd(f) else 'THT top',*n,'DNP' if d else 'Fit'])
print(len(rows),'lines | SMT',tot[True],'| THT',tot[False],'| total fitted',sum(tot.values()))
