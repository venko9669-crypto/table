import json,numpy as np
from math import *
from gen import G,X,zc,P,LT,LB
W=(10+2.3)*9.81/4
def wr(n,d): json.dump(d,open(f'{P}/{n}.test.txt','w'),indent=1,ensure_ascii=False)
g=G[0]; n=np.array([*g['n'],0]);v=np.array(g['v']);R=np.stack([np.cross(n,v),n,v]) # rows local axes
F=np.array(g['F'])-np.array(g['P']); Tt=v*g['lt']
up=np.array([0,0,1.])
h=np.array([-v[0],-v[1],0]);h/=np.linalg.norm(h)
# moment balance about the pivot axis: foot W up, top W down, tie H inward
Rf=hypot(F[0],F[1]);Rt=hypot(Tt[0],Tt[1]);H=W*(Rf+Rt)/Tt[2]
print('W %.1f H %.1f M %.0f'%(W,H,W*Rf))
loc=lambda q:[round(float(c),2) for c in R@q]
wr('leg_load',{"title":"Leg at 10 kg","format":"2.0","target":2,"body":"legs[0]","down":loc(-up),
 "clamps":[{"name":"Pivot bolt","faces":[[0,6.75,2.6],[0,-6.75,2.6]]}],
 "forces":[{"name":"Floor","faces":[[6.75,0,-LB]],"newtons":loc(up*W),"through":loc(F),"supports":False},
           {"name":"Tabletop","faces":[[6.75,0,LT]],"newtons":loc(-up*W+h*H),"through":loc(Tt),"supports":False}],
 "dependsOn":["legs","hub","rails"]})
for nm,i,b in(('seat_a_load',0,'seats_a[0]'),('seat_b_load',1,'seats_b[0]')):
    g=G[i];v=np.array(g['v']);h=np.array([-v[0],-v[1],0]);h/=np.linalg.norm(h)
    d=-v; at=g['lt']-LT; q=d*(at+20); nrm=np.cross(d,[0,0,1.]);nrm/=np.linalg.norm(nrm); wall=(q+nrm*7.65).tolist()
    f=(h*H+np.array([0,0,-W])).tolist()
    wr(nm,{"title":"Rail seat "+"AB"[i]+" at 10 kg","format":"2.0","target":2,"body":b,"down":[0,0,-1],"seconds":"8 h",
     "clamps":[{"name":"Leg","faces":[[round(c,3) for c in wall],[round(c,3) for c in (d*at+nrm*6).tolist()]]}],
     "forces":[{"name":"Rail","faces":[[0,5,-5.15]],"newtons":[round(c,1) for c in f],"supports":False}],
     "dependsOn":["legs","rails"]})
wr('slat_load',{"title":"4 kg on one slat","format":"2.0","target":1.4,"body":"slats[10]","down":[0,0,-1],"maxDeflection_mm":8,
 "clamps":[{"name":"Mug or elbow","faces":[[0,0,5]],"between":{"x":[-20,20]}}],
 "forces":[{"name":"Left rail","spot":[-X,0,-5],"newtons":[0,0,19.6],"supports":False},{"name":"Right rail","spot":[X,0,-5],"newtons":[0,0,19.6],"supports":False}],"dependsOn":["rails"]})
wr('link_load',{"title":"Table hung by an edge","format":"2.0","target":3,"body":"links[0]","down":[0,0,-1],"seconds":60,
 "clamps":[{"name":"One slat","faces":[[3,-5.25,0]]}],
 "forces":[{"name":"Next slat","faces":[[9,24.95,0]],"newtons":[0,25,0],"supports":False}],"dependsOn":[]})
wr('rail_load',{"title":"4 kg on an end slat","format":"2.0","target":2,"body":"rails[0]","down":[0,0,-1],"maxDeflection_mm":4,
 "clamps":[{"name":"Between the legs","faces":[[0,0,-5]],"between":{"y":[-170,170]}}],
 "forces":[{"name":"End slat","spot":[0,250,5],"newtons":[0,0,"-4 kg"]}],"dependsOn":["seats_a","seats_b"]})
# middle joint: opposite legs push the bolt's two ends opposite ways, H each, 20 mm from the centre
n=G[0]['n']; hz=G[1]['n']
wr('hub_load',{"title":"Hub block at 10 kg","format":"2.0","target":3,"body":"hub","down":[0,0,-1],"seconds":"8 h",
 "clamps":[{"name":"Other bolt","faces":[[round(hz[0]*5,3),round(hz[1]*5,3),-3.5+2.6]]}],
 "forces":[{"name":"One pair of legs","faces":[[round(n[0]*5,3),round(n[1]*5,3),3.5+2.6]],"torque_Nmm":[0,0,round(2*20*H)],"supports":False}],
 "dependsOn":["legs","rails"]})
wr('bolt_load',{"title":"Pivot bolt at 10 kg","format":"2.0","target":2,"body":"bolts[0]","down":[0,0,0],
 "allowances":[{"name":"at the thread root","strength":0.52}],
 "clamps":[{"name":"Inside the hub","faces":[[2.5,0,0]],"between":{"z":[-12,12]}}],
 "forces":[{"name":"Leg","spot":[2.5,0,20],"newtons":[round(H,1),0,0],"supports":False},{"name":"Opposite leg","spot":[-2.5,0,-20],"newtons":[-round(H,1),0,0],"supports":False}],
 "dependsOn":["legs","hub"]})
print('push per leg on the hub %.0f N, floor %.0f N'%(H,W))

# foot, on uneven ground: two legs carry everything
for nm,i,b in(('foot_load',0,'feet_a[0]'),):
    g=G[i];v=np.array(g['v']);ex=g['lf']-LB
    nrm=np.cross(v,[0,0,1.]);nrm/=np.linalg.norm(nrm)
    wr(nm,{"title":"Foot, uneven ground","format":"2.0","target":2,"body":b,"down":[0,0,-1],"seconds":"8 h",
     "clamps":[{"name":"Leg","faces":[[round(float(c),3) for c in v*(ex+14)+nrm*7.65],[round(float(c),3) for c in v*ex+nrm*4]]}],
     "forces":[{"name":"Floor","faces":[[0,0,0]],"newtons":[0,0,round(2*W,1)],"supports":False}],"dependsOn":["legs"]})
