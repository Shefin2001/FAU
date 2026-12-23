import sys,math; sys.path.insert(0,'.')
c=open('check_curved_track.py',encoding='utf-8').read(); exec(c[:c.index("z=np.linspace(-ze,ze,80)")])
from shapely.geometry import LineString
from shapely.ops import unary_union,polygonize
from shapely import set_precision
# --- sketch check: 8 lines, 1 circle (centre C), 3 trims
R=12.5; Cc=11.5; zf=math.sqrt(R*R-10.8**2)
pts={'O':(0,0),'D':(0,5.3),'C':(0,11.5),'E':(10,5.3),'F':(10,.7),'G':(10,-3),'H':(0,-3)}
seg=[('O','D'),('D','C'),('D','E'),('E','F'),('F','G'),('G','H'),('H','O')]
ln=[LineString([pts[a],pts[b]]) for a,b in seg]+[LineString([(10,.7),(4,.7)])]
tt=np.linspace(0,2*np.pi,20001)+1e-5; cir=LineString([(R*math.sin(t),Cc-R*math.cos(t)) for t in tt])
X=sorted({(round(p.centroid.x,3),round(p.centroid.y,3)) for l in ln for I in[cir.intersection(l)] if not I.is_empty for p in getattr(I,'geoms',[I])}); print('circle crossings',X,'-> pieces',len(X),'trim',len(X)-1,'+ 1 overhang')
arcz=np.linspace(0,zf,4001); keep=[l for l,(a,b) in zip(ln,seg) if (a,b)!=('D','C')]+[LineString([(q,Cc-math.sqrt(R*R-q*q)) for q in arcz]),LineString([(zf,.7),(10,.7)])]
print('regions',[round(p.area,3) for p in polygonize(unary_union([set_precision(k,1e-7) for k in keep]))])
# --- solids
arc3=cq.Edge.makeThreePointArc(P(0,-1),P(R*math.sin(math.asin(zf/R)/2),Cc-R*math.cos(math.asin(zf/R)/2)),P(zf,.7))
low=cq.Wire.assembleEdges([arc3,L(P(zf,.7),P(10,.7)),L(P(10,.7),P(10,-3)),L(P(10,-3),P(0,-3)),L(P(0,-3),P(0,-1))])
up=cq.Wire.assembleEdges([arc3,L(P(zf,.7),P(10,.7)),L(P(10,.7),P(10,5.3)),L(P(10,5.3),P(0,5.3)),L(P(0,5.3),P(0,-1))])
def rv(w,A): s=cq.Solid.revolve(w,[],A,VV(0,66,0),VV(0,66,1)); return s if s.Center().x<0 else s.mirror('YZ')
res={}
for A in(8.5,7.5):
    t2=side(A).fuse(side(A,False)).clean(); env=rv(low,A).fuse(rv(up,4.5)).clean(); fl=env.cut(t2).cut(ball); res[A]=fl
    h=fl.fuse(fl.mirror('YZ')).clean(); print(A,fl.isValid(),len(fl.Solids()),'quarter',round(fl.Volume(),3),'half',round(h.Volume(),3),len(h.Solids()),'faces',len(fl.Faces()),'overlap',fl.intersect(t2).Volume(),fl.intersect(ball).Volume())
# --- picture
A=8.5; lowS,upS=rv(low,A),rv(up,4.5); env=lowS.fuse(upS).clean(); fl=res[A]
f,ax=plt.subplots(2,3,figsize=(20,14.5)); ax=ax.ravel()
def out(a): a.set_aspect('equal'); a.set_xticks([]); a.set_yticks([])
a=ax[0]; T='#00695c'
for i,(p,q,t,col,off) in enumerate([('O','D','5.3 up','#777',(1.3,0)),('D','C','6.2 up','#6a1b9a',(1.3,0)),('D','E','10 right',T,(0,.7)),('E','F','4.6 down',T,(-1.9,0)),('F','G','3.7 down',T,(-1.9,0)),('G','H','10 left',T,(0,-.75)),('H','O','3 up',T,(1.1,-.2))],1):
    (x0,y0),(x1,y1)=pts[p],pts[q]; arrow(a,x0,y0,x1,y1,col); mx,my=(x0+x1)/2,(y0+y1)/2; num(a,mx,my,i,col); a.text(mx+off[0],my+off[1],t,color=col,ha='center',va='center',fontsize=15)
arrow(a,10,.7,4,.7,'#ef6c00'); num(a,6.6,.7,8,'#ef6c00'); a.text(4.9,1.35,'6 left (start at F)',color='#ef6c00',ha='center',fontsize=14)
for k,(x,y) in pts.items(): a.plot(x,y,'ko',ms=7); a.text(x+(.35 if x>5 else -.35),y,{'O':'O = origin','C':'C (0, 11.5)'}.get(k,k),ha='left' if x>5 else 'right',va='center',fontsize=14,weight='bold')
triad2(a,6,8,1.6); a.set_xlim(-4.2,11.6); a.set_ylim(-4.2,12.6); out(a); a.set_title('1   Sketch on x = 0: 8 lines',fontsize=17)
def bs(a):
    a.plot([0,0,10,10,0],[-3,5.3,5.3,-3,-3],'k',lw=2.5); a.plot([0,0],[5.3,11.5],color='#6a1b9a',lw=2); a.plot([10,4],[.7,.7],'k',lw=2.5); t=np.linspace(0,2*np.pi,500); a.plot(R*np.sin(t),Cc-R*np.cos(t),color='#2e7d32',lw=2.5)
a=ax[1]; bs(a); a.plot(0,11.5,'o',color=XC,ms=9); a.annotate('centre = C\n(not the origin)\ndiameter 25.0',(0,11.5),(3,14),color=XC,fontsize=15,weight='bold',arrowprops=dict(arrowstyle='->',color=XC,lw=2))
def xx(deg,s,dx,dy): x,y=R*math.sin(math.radians(deg)),Cc-R*math.cos(math.radians(deg)); a.plot(x,y,'x',color=XC,ms=17,mew=5,zorder=9); num(a,x+dx,y+dy,s,XC)
xx(-100,1,1.7,0); xx(42,2,-1.5,.6); a.plot(4.4,.7,'x',color=XC,ms=17,mew=5,zorder=9); num(a,3.2,2.0,3,XC); a.set_xlim(-14,14); a.set_ylim(-4.2,25); out(a); a.set_title('2   One circle, then trim 3 pieces',fontsize=17)
a=ax[2]; qz=np.linspace(0,zf,200); qy=Cc-np.sqrt(R*R-qz**2); a.fill(np.r_[qz,10,10,0],np.r_[qy,.7,-3,-3],fc=BLU,ec='k',lw=2.5); a.fill(np.r_[qz,10,10,0],np.r_[qy,.7,5.3,5.3],fc=GRN,ec='k',lw=2.5); a.text(4.5,2.9,'2  block: 4.5°',fontsize=19,ha='center',weight='bold'); a.text(5.6,-1.9,'1  film: same angle\nas your track',fontsize=17,ha='center',va='center',weight='bold'); a.set_xlim(-.6,10.6); a.set_ylim(-4.2,6.5); out(a); a.set_title('3   Two closed regions must be left',fontsize=17)
D=(-1,.55,-.85); K=dict(weight='bold',fontsize=15); half_t=side(A)
v=V3(ax[3],D,(-4.8,.8,4.5),7.6); v.solid(lowS,BLU); v.solid(upS,GRN); v.arrow((-.5,6.3,0),(-5,6.6,0),'#ef6c00',r=.12); v.text((-2.6,7.5,0),'towards −x',color='#ef6c00',**K); v.text((-6.7,.1,4),'film',**K); v.text((-5.2,3,5),'block',**K); v.triad((-9,-4.6,0),1.8); v.show(); ax[3].set_title('4   Pull both around the ring axis',fontsize=17)
v=V3(ax[4],D,(-2,7,2),17); v.solid(env,BLU); v.solid(side(A).fuse(side(A,False)).clean(),'#90a4ae',.45); v.add(mesh(ball,.02,.1),'#ffb74d',.4); v.text((-7,10.5,-7),'cutter: ball',**K); v.text((-3,-3.6,-10),'cutter: track',**K); v.show(); ax[4].set_title('5   Combine: cut the track AND the ball out',fontsize=17)
v=V3(ax[5],D,(-4.8,.8,4.5),7.6); v.solid(fl,BLU); v.add(mesh([k for k in fl.Faces() if k.geomType()=='SPHERE'][0],.004,.05),'#fb8c00') if False else None; v.triad((-9,-4,0),1.8); v.show(); ax[5].set_title('6   Result: the fluid (quarter)',fontsize=17)
f.suptitle('The fluid: rough outline first, then cut the track and the ball out of it',fontsize=21,weight='bold'); f.subplots_adjust(left=.02,right=.99,bottom=.02,top=.91,wspace=.06,hspace=.12); f.savefig('out/fluid_from_solids.png',dpi=88)
