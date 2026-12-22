import math,sys,json
from math import *
from geo import solve,legs
from shapely.geometry import Point,Polygon,LineString,box
from shapely.ops import unary_union
from shapely import affinity as af
E=20.0
def core(e=E,dz=3.5,fit=9.8,G=None):
    a,zc,Rt,X=solve(e,170,40,dz,400,325,16); G=G or legs(e,X,170,zc,dz)
    P=[g['P'][:2] for g in G]
    s=[Point(p).buffer(fit) for p in P]
    for g in G:   # bolt heads/nuts sit outside each leg
        n=g['n']; c=(n[0]*(e+7.5),n[1]*(e+7.5)); t=(-n[1],n[0])
        s.append(Polygon([(c[0]+t[0]*k*4.6+n[0]*m,c[1]+t[1]*k*4.6+n[1]*m) for k,m in((-1,-3),(1,-3),(1,5.1),(-1,5.1))]))
    # rails in the two wide gaps
    m=((P[0][0]+P[1][0])/2,(P[0][1]+P[1][1])/2); L=hypot(*m); u=(m[0]/L,m[1]/L)
    r=18.3; rails=[(u[0]*r,u[1]*r),(-u[0]*r,-u[1]*r)]
    for k in (1,-1):
        U=(u[0]*k,u[1]*k); t=(-U[1],U[0])
        for lo,hi,h in ((-13.5,8,7),(-6,9.2,2)):
            s.append(Polygon([((r+m)*U[0]+t[0]*q,(r+m)*U[1]+t[1]*q) for m,q in((lo,-h),(hi,-h),(hi,h),(lo,h))]))
    return unary_union(s),P,rails,G,X,zc
# link outline in chain axes: y along chain -> x here, z -> y ; top (+4.6..5) faces inward (left of travel)
def link():
    l=unary_union([Point(0,0).buffer(7),Point(20,0).buffer(7),box(0,-4.5,20,4.6)])
    return l.intersection(box(-9,-9,29,5.0))
LK=link()
def wind(e=E,start=0,turn=1,gap=0.25,n=26,flip=1):
    C,P,rails,G,X,zc=core(e); C=C.buffer(gap)
    link=LK if flip>0 else af.scale(LK,1,-1,origin=(0,0))
    # first slat: closest to the core along direction start
    d=(cos(start),sin(start)); r=20
    pts=[]; placed=[]; angs=[]
    def pose(p,a): return af.translate(af.rotate(link,degrees(a),origin=(0,0)),p[0],p[1])
    best=None
    r=60
    while r>10:
        p=(d[0]*r,d[1]*r)
        ok=False
        a=start+pi/2
        if pose(p,a).intersects(C): break
        r-=0.25
    r+=0.25; pts=[(d[0]*r,d[1]*r)]; a=start+pi/2-0.6
    tree=[C]
    for i in range(n-1):
        # turn inward (left) as far as possible
        old=unary_union([C]+placed[:-1]) if len(placed)>1 else C
        prev=placed[-1] if placed else None
        aa=(angs[-1] if angs else start+pi/2-0.7); lo=None
        # sweep from sharp left turn down to right
        k=radians(75) if angs else radians(80)
        while k>-radians(40):
            t=aa+k; s=pose(pts[-1],t)
            if not s.intersects(old): lo=t;break
            k-=radians(0.5)
        if lo is None: return None
        angs.append(lo); placed.append(pose(pts[-1],lo).buffer(gap/2))
        pts.append((pts[-1][0]+20*cos(lo),pts[-1][1]+20*sin(lo)))
    A=unary_union(placed+[C]+[Point(p).buffer(5) for p in pts])
    from shapely import minimum_bounding_radius
    return minimum_bounding_radius(A)*2,pts,angs,placed,C,(P,rails,G,X,zc)
if __name__=="__main__":
    res=[]
    for fl in (1,-1):
        for s in range(0,360,12):
            w=wind(start=radians(s),flip=fl)
            if w: res.append((w[0],fl,s,max(degrees(b-a) for a,b in zip(w[2],w[2][1:]))))
    res.sort(); print(res[:6],len(res))
    b=res[0]; w=wind(start=radians(b[2]),flip=b[1])
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    f,ax=plt.subplots(figsize=(7,7))
    for g in getattr(w[4],'geoms',[w[4]]): ax.fill(*g.exterior.xy,color='#ccc')
    for q in w[3]: ax.plot(*q.exterior.xy,lw=.8)
    for p in w[1]: ax.add_patch(plt.Circle(p,5,color='#d97',alpha=.7))
    for p in w[5][0]: ax.add_patch(plt.Circle(p,7.5,color='#456'))
    for p in w[5][1]: ax.add_patch(plt.Circle(p,5,color='#5a5'))
    ax.set_aspect('equal'); ax.set_title('Ø%.1f'%w[0]); plt.savefig('roll.png',dpi=70)
