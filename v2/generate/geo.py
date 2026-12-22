import math
from math import *
def solve(e,Y=170,ft=40,dz=3.5,zr=400,Lh=325,at=14):
    # target pivot height: choose so mean leg has at (top gap) and ft (foot gap) along axis
    L=650+at+ft; sa=(zr-0)/L; a=asin(sa); zc=zr-(Lh+at)*sa
    Rt=hypot((Lh+at)*cos(a),e); X=sqrt(Rt*Rt-Y*Y)
    return a,zc,Rt,X
def legs(e,X,Y,zc,dz,zr=400):
    out=[]
    for i,(sx,sy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
        th=atan2(sy*Y,sx*X); R=hypot(X,Y); d=asin(e/R); ph=th-d
        zp=zc+(dz if i%2==0 else -dz)
        n=(-sin(ph),cos(ph)); P=(e*n[0],e*n[1],zp); T=(sx*X,sy*Y,zr)
        v=[T[k]-P[k] for k in range(3)]; l=sqrt(sum(c*c for c in v)); v=[c/l for c in v]
        lf=zp/v[2]; F=[P[k]-v[k]*lf for k in range(3)]
        out.append(dict(ph=ph,P=P,v=v,lt=l,lf=lf,F=F,al=asin(v[2]),n=n))
    return out
def segd(p,u,q,v,L=325,N=400):
    b=9e9
    for i in range(N+1):
        s=-L+2*L*i/N; a=[p[k]+s*u[k] for k in range(3)]
        t=max(-L,min(L,sum((a[k]-q[k])*v[k] for k in range(3))))
        b=min(b,dist(a,[q[k]+t*v[k] for k in range(3)]))
    return b
if __name__=="__main__":
  for e in (19,19.5,20,20.5,21,22):
    a,zc,Rt,X=solve(e); G=legs(e,X,170,zc,3.5)
    # folding sweep
    w=[]
    for f in [i/12 for i in range(13)]:
        D=[]
        for g in G:
            al=g['al']+(pi/2-g['al'])*f
            D.append((g['P'],(cos(al)*cos(g['ph']),cos(al)*sin(g['ph']),sin(al))))
        w.append(min(segd(*D[i],*D[j]) for i in range(4) for j in range(i)))
    print(e,'X%.1f zc%.1f'%(X,zc),'min leg gap open %.2f sweep %.2f'%(w[0]-15,min(w)-15),'al',[round(degrees(g['al']),2) for g in G][:2],'lt',[round(g['lt'],1) for g in G][:2],'lf',[round(g['lf'],1) for g in G][:2])
    if e==20.5:
        for g in G: print('   F',[round(c,1) for c in g['F']],'P',[round(c,2) for c in g['P']],'ph',round(degrees(g['ph']),2))
