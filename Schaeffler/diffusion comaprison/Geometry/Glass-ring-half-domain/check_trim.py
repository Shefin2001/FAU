# checks the drawing order and the list of pieces to trim
import numpy as np, math
from shapely.geometry import LineString, Point
from shapely.ops import unary_union, polygonize
C=(0,.498); n=20000
def circ(R): t=np.linspace(0,2*np.pi,n+1)[:-1]+1e-5; return LineString([(R*math.sin(a),C[1]+R*math.cos(a)) for a in np.r_[t,t[0]]])
L={'OC':[(0,0),(0,.498)],'CA':[(0,.498),(0,54.998)],'axis':[(0,54.998),(10,54.998)],
'OD':[(0,0),(0,-5.702)],'DE':[(0,-5.702),(10,-5.702)],'EF':[(10,-5.702),(10,-10.302)],'FG':[(10,-10.302),(10,-11.002)],'DB':[(0,-5.702),(0,-12.702)],
'BH':[(0,-12.702),(0,-16.002)],'HI':[(0,-16.002),(10,-16.002)],'IG':[(10,-16.002),(10,-11.002)],'F5':[(10,-10.302),(5,-10.302)],'G5':[(10,-11.002),(5,-11.002)]}
lines={k:LineString(v) for k,v in L.items()}; lines['big']=circ(13.2); lines['small']=circ(12.5)
for k in ('big','small'):
    pts=set()
    for j,l in lines.items():
        if j in('big','small'): continue
        I=lines[k].intersection(l.buffer(1e-9)) if False else lines[k].intersection(l)
        for g in getattr(I,'geoms',[I]):
            if not g.is_empty: p=g.centroid; pts.add((round(math.degrees(math.atan2(p.x,-(p.y-C[1]))),2),round(p.x,3),round(p.y,3),j))
    print(k,sorted(pts))
arc=lambda R,z0,z1:LineString([(z,C[1]-math.sqrt(R*R-z*z)) for z in np.linspace(z0,z1,4001)])
ze=math.sqrt(13.2**2-11.5**2); zt=math.sqrt(12.5**2-10.8**2)
kept=[lines[k] for k in('DE','EF','FG','DB','BH','HI','IG')]+[arc(13.2,0,ze),arc(12.5,0,zt),LineString([(ze,-11.002),(10,-11.002)]),LineString([(zt,-10.302),(10,-10.302)])]
from shapely import set_precision
P=list(polygonize(unary_union([set_precision(k,1e-7) for k in kept]))); print('regions',len(P),[round(p.area,4) for p in P], 'ze',ze,'zt',zt)
