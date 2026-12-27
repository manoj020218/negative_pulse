"""Single-layer negotiated router: python route.py <workdir>. Reads geom.json, writes routes.json."""
import json,sys,math,time
import numpy as np
from pathlib import Path
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra
from scipy.ndimage import distance_transform_edt as edt
from matplotlib.path import Path as MP
from board_data import *
O=Path(sys.argv[1]); pads=json.loads((O/'geom.json').read_text()); S=.25; NX=int(W/S)+1; NY=int(H/S)+1
Y,X=np.mgrid[0:NY,0:NX]*S; N=NX*NY; ids=np.arange(N).reshape(NY,NX)
E=[(0,1,1.),(1,0,1.),(1,1,1.4142),(1,-1,1.4142)]; src=[];dst=[];ln=[]
for dy,dx,l in E:
    a=ids[:NY-dy, max(0,-dx):NX-max(0,dx)]; c=ids[dy:, max(0,dx):NX+min(0,dx)]
    src+=[a.ravel(),c.ravel()]; dst+=[c.ravel(),a.ravel()]; ln+=[np.full(a.size*2,l)]
src=np.concatenate(src);dst=np.concatenate(dst);ln=np.concatenate(ln)
bd=lambda B:np.hypot(np.maximum(np.maximum(B[0]-X,X-B[2]),0),np.maximum(np.maximum(B[1]-Y,Y-B[3]),0))
w=lambda n:WIDTH.get(n,.5); cl=lambda a,c:max(CLEAR.get(a,.42),CLEAR.get(c,.42))
skip={'GND','','CAP_NEG','LOCK_NEG'}
nets=sorted({q['net'] for q in pads if q['net'] not in skip and not q['net'].startswith('unconn')},key=lambda n:(n not in('RECT','T1','CHARGE'),n))
pdist=[(q,bd(q['box'])) for q in pads]; pz={n:edt(~MP(z).contains_points(np.c_[X.ravel(),Y.ravel()],radius=.01).reshape(NY,NX))*S for n,z in P.items()}
hard={}
for n in nets:
    h=w(n)/2; k=(X<.6+h)|(X>W-.6-h)|(Y<.6+h)|(Y>H-.6-h)
    for (x,y),kr in zip(HOLES,HOLE_KEEP): k|=np.hypot(X-x,Y-y)<kr+h
    for q,d in pdist:
        if q['net']!=n: k|=d<h+cl(n,q['net'])
    for z,d in pz.items(): k|=d<h+cl(n,z)
    for B in KEEP+NKEEP.get(n,[]): k|=(X>B[0])&(X<B[2])&(Y>B[1])&(Y<B[3])
    hard[n]=k
hist=np.zeros((NY,NX)); used={}
def inside(q,n):
    B=q['box']; m=min(.2,(B[2]-B[0])/2-.18,(B[3]-B[1])/2-.18); k=(X>=B[0]+m)&(X<=B[2]-m)&(Y>=B[1]+m)&(Y<=B[3]-m); return k
def route(n,pf):
    occ=np.zeros((NY,NX))
    for o,(cells,_) in used.items():
        if o==n: continue
        occ+=(cells<(w(n)+w(o))/2+cl(n,o))
    cost=1+hist+pf*occ; k=hard[n]; c=np.where(k,1e6,cost).ravel()
    g=csr_matrix((ln*(c[src]+c[dst])/2,(src,dst)),shape=(N,N))
    todo=[q for q in pads if q['net']==n]; q0=todo.pop(0); tree=inside(q0,n)
    dup=[q for q in todo if q['ref']==q0['ref'] and q['pin']==q0['pin']]
    for q in dup: tree|=inside(q,n); todo.remove(q)
    segs=[]; bad=0
    while todo:
        d,pr,_=dijkstra(g,indices=np.flatnonzero(tree),min_only=True,return_predecessors=True)
        best=min(todo,key=lambda q:np.where(inside(q,n).ravel(),d,np.inf).min()); t=int(np.argmin(np.where(inside(best,n).ravel(),d,np.inf)))
        if d[t]>9e5: bad+=1
        path=[t]
        while pr[path[-1]]>=0: path.append(int(pr[path[-1]]))
        segs.append(path); tree.ravel()[path]=True; tree|=inside(best,n); todo.remove(best)
        for q in [q for q in todo if q['ref']==best['ref'] and q['pin']==best['pin']]: tree|=inside(q,n); todo.remove(q)
    m=np.ones((NY,NX),bool)
    for s in segs: m.ravel()[s]=False
    used[n]=(edt(m)*S if segs else np.full((NY,NX),99.),segs); return bad
t0=time.time(); pf=.5; best=None
bad={}; redo=set(nets)
for it in range(200):
    for n in nets:
        if n in redo: bad[n]=route(n,pf)
    pf=min(pf*1.3,60)
    conf=[]
    for i,a in enumerate(nets):
        for c in nets[i+1:]:
            k=np.zeros(N,bool)
            for s in used[a][1]: k[s]=True
            k=k.reshape(NY,NX)&(used[c][0]<(w(a)+w(c))/2+cl(a,c)-.03)
            if k.any(): conf.append((a,c,int(k.sum()),round(float(X[k].mean()),1),round(float(Y[k].mean()),1))); hist[max(0,int(Y[k].min()/S)-2):int(Y[k].max()/S)+3,max(0,int(X[k].min()/S)-2):int(X[k].max()/S)+3]+=.0; hist[k]+=2
    tot=sum(z[2] for z in conf)+1000*sum(bad.values())
    if best is None or tot<best[0]: best=(tot,conf,{n:z for n,z in bad.items() if z},{n:used[n][1] for n in nets})
    redo={z for q in conf for z in q[:2]}
    if tot==0 or time.time()-t0>40: break
def simp(p):
    o=[p[0]]
    for a,c,e in zip(p,p[1:],p[2:]):
        if (c-a)!=(e-c): o.append(c)
    return o+[p[-1]]
out=[dict(net=n,w=w(n),pts=[(round(i%NX*S,3),round(i//NX*S,3)) for i in simp(s)]) for n,ss in best[3].items() for s in ss if len(s)>1]
(O/'routes.json').write_text(json.dumps(out)); print('iter',it+1,'time',round(time.time()-t0),'score',best[0],'\nconflicts',best[1],'\nblocked',best[2])
