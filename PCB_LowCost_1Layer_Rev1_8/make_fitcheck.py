"""python make_fitcheck.py <workdir>: 1:1 A4 component-side sheet with real drill holes and rulers. Run after make_fab.sh."""
import sys,re,zipfile,subprocess,os,pymupdf as F
from board_data import *
O=os.path.abspath(sys.argv[1]); R='JNX-NPG-1L_rev1.8'; m=72/25.4
subprocess.run(['C:/Program Files/KiCad/10.0/bin/kicad-cli.exe','pcb','export','pdf','--mode-single','--black-and-white','-l','F.SilkS,F.Fab,Edge.Cuts','-o',O+'/bw.pdf','JNX-NPG-1L.kicad_pcb'],check=True,stdout=subprocess.DEVNULL)
z=zipfile.ZipFile(f'fab/{R}_GERBERS.zip'); t=z.read(next(n for n in z.namelist() if n.endswith('.drl'))).decode()
tl=dict(re.findall(r'^T(\d+)C([\d.]+)',t,re.M)); cur=None; H=[]
for l in t.splitlines():
    if q:=re.fullmatch(r'T(\d+)',l): cur=q[1]
    elif q:=re.match(r'X(-?[\d.]+)Y(-?[\d.]+)',l): H.append((float(q[1]),-float(q[2]),float(tl[cur])))
d=F.open(O+'/bw.pdf'); p=d[0]; P=lambda x,y:F.Point(x*m,y*m)
for x,y,D in H:
    p.draw_circle(P(x,y),D/2*m,width=.5); r=D/2+.4 if D>2.5 else .35
    p.draw_line(P(x-r,y),P(x+r,y),width=.3); p.draw_line(P(x,y-r),P(x,y+r),width=.3)
p.draw_rect(F.Rect(P(100,60),P(100+W,124)),width=.7)
p.draw_rect(F.Rect(P(112.5,60),P(157.5,80)),width=.5,dashes='[3 3] 0')
T=lambda x,y,s,f=9:p.insert_text(P(x,y),s,fontsize=f)
(a,b),(c,_),(e,g),(h,_)=HOLES
T(100,36,'JNX-NPG-1L rev 1.8 - FIT CHECK, COMPONENT SIDE (top view)',12)
T(100,41,'Print A4 landscape, "Actual size" / 100 %. Do NOT use "Fit to page".')
T(100,46,'Board 70 x 64 mm. Dashed box = 45 x 20 mm enclosure opening zone.')
T(100,51,f'Hole centres: H1-H2 = {c-a:g} mm, H1 and H2 = {b:g} mm from terminal edge, H3-H4 = {h-e:g} mm, front to rear = {g-b:g} mm.')
def ruler(x0,y0,vert):
    A=(lambda i,k:P(x0-k,y0+i)) if vert else (lambda i,k:P(x0+i,y0+k))
    p.draw_line(A(0,0),A(100,0),width=.5)
    for i in range(101): p.draw_line(A(i,0),A(i,4 if i%10==0 else 3 if i%5==0 else 1.8),width=.3)
    for i in range(0,101,10): p.insert_text(A(i,8)+((-6,3) if vert else (0,0)),str(i),fontsize=7)
ruler(100,135,False); ruler(85,40,True)
T(100,149,'Both rulers must measure exactly 100 mm. If not, the print is scaled: print again.')
d.save(f'fab/{R}_FIT_CHECK_1to1.pdf'); p.get_pixmap(dpi=170,clip=F.Rect(P(65,28),P(235,155))).save(O+'/fit.png')
print('holes',len(H),'mounting',[q for q in H if q[2]>2.5])
