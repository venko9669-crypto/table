import numpy as np, json, os
from math import *
from gen import G,X,zc,E,DZ,V,P,f,Y
from roll import wind
def M(o,x,y,z): 
    m=np.eye(4); m[:3,0]=x;m[:3,1]=y;m[:3,2]=z;m[:3,3]=o; return m
def T(*o): return M(o,(1,0,0),(0,1,0),(0,0,1))
RZ=M((0,0,0),(-1,0,0),(0,-1,0),(0,0,1))
RAILR=18.3
best=None
for s0 in range(0,360,6):
    w=wind(start=radians(s0),flip=-1)
    if w and (best is None or w[0]<best[0]): best=w
D,pts,angs=best[0],best[1],best[2]
C5=(P0:=[g['P'] for g in G])
mid=((P0[0][0]+P0[1][0])/2,(P0[0][1]+P0[1][1])/2); L=hypot(*mid); u=(mid[0]/L,mid[1]/L)
H=max(-min(p[1] for p in pts),0)+7.5
SH=52
B=M((0,0,H),(0,1,0),(0,0,1),(1,0,0)) # bundle (x,y,z)->world (z,x,y)
B=np.array([[0,0,1,SH],[1,0,0,0],[0,1,0,H],[0,0,0,1]],float)
items=[]  # name part open packed
def add(n,p,o,k): items.append((n,p,o,k))
XL=337.6
for j in range(26):
    y=-250+20*j
    o=T(0,y,410)
    a=angs[j] if j<25 else angs[24]
    k=B@M((pts[j][0],pts[j][1],-SH),(0,0,-1),(cos(a),sin(a),0),(sin(a),-cos(a),0))
    tie=j in(3,22)
    # slats keep the turn of the link that grips them; tie holes face down when open
    add(f's{j+1}','slat_tie' if tie else 'slat',o,k)
    if tie:
        for q,sx in enumerate((1,-1)): add(f'pin{j}_{q}','pin',o@T(sx*X,0,0),k@T(sx*X,0,0))
    if j<25:
        add(f'r{j+1}','link',o@T(XL,0,0),k@T(XL,0,0))
        add(f'l{j+1}','link',o@T(-XL,20,0)@RZ,k@T(-XL,20,0)@RZ)
    if j==0: add('cap_r','end_cap',o@T(XL,0,0),k@T(XL,0,0))
    if j==25: add('cap_l','end_cap',o@T(-XL,0,0)@RZ,k@T(-XL,0,0)@RZ)
for i,g in enumerate(G):
    n=np.array([*g['n'],0]); v=np.array(g['v']); p=np.array(g['P'])
    zb=np.array([0,0,1.])
    o=M(p,np.cross(n,v),n,v); k=B@M((p[0],p[1],p[2]-zc),np.cross(n,zb),n,zb)
    add(f'leg{i+1}','leg',o,k)
    inv=np.linalg.inv(o)
    t='ab'[i%2]; rot=RZ if i in(2,3) else np.eye(4)
    top=(X*(1 if i in(0,3) else -1),Y*(1 if i<2 else -1),400)
    c=T(*top)@rot; add(f'seat{i+1}','corner_'+t,c,k@inv@c)
    F=T(*g['F'])@rot; add(f'foot{i+1}','foot_'+t,F,k@inv@F)
hub=T(0,0,zc); add('hub','hub',hub,B)
for q,(i,dz) in enumerate(((0,DZ),(1,-DZ))):
    n=np.array([*G[i]['n'],0]); x=np.cross((0,0,1.),n)
    b=M((0,0,dz),x,np.cross(n,x),n); add('bolt'+'ab'[q],'bolt',hub@b,B@b)
    nt=b@T(0,0,-(E+7.5)-5); add('nut'+'ab'[q],'nut',hub@nt,B@nt)
for q,sx in enumerate((1,-1)):
    o=T(sx*X,0,400); uu=np.array([u[0]*sx,u[1]*sx,0]); zb=np.array([0,0,1.])
    k=B@M((uu[0]*RAILR,uu[1]*RAILR,0),np.cross(zb,-uu),zb,-uu)
    add(f'rail{q+1}','rail',o,k)
    for h,yy in enumerate((250,-250)): add(f'clip{2*q+h+1}','clip',o@T(0,yy,0)@(RZ if h else np.eye(4)),k@T(0,yy,0)@(RZ if h else np.eye(4)))

    for h,yy in enumerate((190,-190)): (add(f'tclip{2*q+h+1}','tie_clip',o@T(0,yy,0),k@T(0,yy,0)),add(f'lock{2*q+h+1}','lock_pin',o@T(0,yy,0),k@T(0,yy,0)))
pl=lambda m:f'place(origin: {V(m[:3,3])}, z: {V6(m[:3,2])}, x: {V6(m[:3,0])})'
def V6(v): return '['+', '.join(('%.7f'%c).rstrip('0').rstrip('.') if abs(c)>1e-7 else '0' for c in v)+']'
def pl2(a,b):
    q=lambda F,i:f'[{F(a[:3,i])}, {F(b[:3,i])}][packed]'
    return f'place(origin: {q(V,3)}, z: {q(V6,2)}, x: {q(V6,0)})'

from collections import defaultdict
by=defaultdict(list)
for it in items: by[it[1]].append(it)
names=dict(slat='slats',slat_tie='tie_slats',link='links',end_cap='caps',leg='legs',corner_a='seats_a',corner_b='seats_b',foot_a='feet_a',foot_b='feet_b',hub='hub',bolt='bolts',nut='nuts',rail='rails',clip='clips',tie_clip='tie_clips',lock_pin='clip_pins',pin='pins')
def write(fn,state,title):
    out=f'partdown 2\nassembly "{title}" {{\n'
    if state is None: out+='  param packed: count = 0 in 0..1 "Rolled up: 0 no, 1 yes"\n'
    for p,l in by.items():
        out+=f'  use {names[p]} = part("{p}.part"'+(f', copies: {len(l)}' if len(l)>1 else '')+')\n'
    for p,l in by.items():
        for i,it in enumerate(l):
            tgt=names[p]+(f'[{i}]' if len(l)>1 else '')
            out+=f'  joint at_{it[0]} = fixed(world, {tgt}.base, same_way: true, offset_a: '+(pl2(it[2],it[3]) if state is None else pl(it[2+state]))+')\n'
    open(f'{P}/{fn}.txt','w').write(out+'}\n')
write('main.asm',None,'Roll-up table')
json.dump([(n,p,o.tolist(),k.tolist()) for n,p,o,k in items],open('items.json','w'))
print('roll dia %.1f'%D,'H %.1f'%H,len(items),{p:len(l) for p,l in by.items()})
