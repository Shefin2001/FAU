import sys,math; sys.path.insert(0,'.')
c=open('check_curved_track.py',encoding='utf-8').read(); exec(c[:c.index("z=np.linspace(-ze,ze,80)")])
def rv(w,A): s=cq.Solid.revolve(w,[],A,VV(0,66,0),VV(0,66,1)); return s if s.Center().x<0 else s.mirror('YZ')
res={}
for T in(.7,):
  w1=cq.Wire.makePolygon([P(0,T),P(10,T),P(10,-3),P(0,-3)],close=True)
  for A in(8.5,7.5):
    t2=side(A).fuse(side(A,False)).clean(); env=rv(w1,A); fl=env.cut(t2).cut(ball); res[A]=(env,fl,t2); h=fl.fuse(fl.mirror('YZ')).clean()
    print('T',T,'A',A,'valid',fl.isValid(),'solids',len(fl.Solids()),'quarter',round(fl.Volume(),3),'half',round(h.Volume(),3),len(h.Solids()),h.isValid(),'overlap',fl.intersect(t2).Volume(),fl.intersect(ball).Volume())
    for k in fl.Faces(): b=k.BoundingBox(); print('  ',k.geomType(),round(k.Area(),3),[round(q,3) for q in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
r=66-.7; cph=(r*r-54.998**2-12.7**2)/(2*54.998*12.7); ph=math.acos(cph); th=math.asin(12.7*math.sin(ph)/r); print('ball leaves the top at z=0:',round(math.degrees(th),2),'deg, x',round(12.7*math.sin(ph),2),'corner in the fluid',round(180-math.degrees(ph-th),1),'deg')
A=8.5; env,fl,t2=res[A]; D=(-1,.55,-.85); K=dict(weight='bold',fontsize=15)
f,ax=F(4,(1,1.05,1.05,1.05)); f.set_size_inches(22,8.5); a=ax[0]; TT='#00695c'; pp=[(0,0),(0,.7),(10,.7),(10,-3),(0,-3),(0,0)]
a.fill([0,10,10,0],[.7,.7,-3,-3],fc=BLU)
for i,((p,q),t,o) in enumerate(zip(zip(pp[:-1],pp[1:]),['0.7 up','10 right','3.7 down','10 left','3 up'],[(-2.2,.55),(0,.9),(-2.3,0),(0,-1.0),(1.7,0)]),1): arrow(a,*p,*q,TT); m=((p[0]+q[0])/2,(p[1]+q[1])/2); num(a,*m,i,TT); a.text(m[0]+o[0],m[1]+o[1],t,color=TT,fontsize=15,ha='center',va='center')
a.plot(0,0,'ko',ms=8); a.text(-.5,-.35,'O = origin',ha='right',va='center',fontsize=14,weight='bold'); triad2(a,3.5,2.8,1.6); a.set_xlim(-5,11); a.set_ylim(-5,5.4); a.set_aspect('equal'); a.axis('off'); a.set_title('1   Rectangle on x = 0',fontsize=17)
v=V3(ax[1],D,(-4.8,-.5,4.5),8.8,(1200,1300)); v.solid(env,BLU); v.arrow((-1,3,0),(-6,3.3,0),'#ef6c00',r=.13); v.text((-3.4,5.0,0),'around the ring axis,\ntowards −x',color='#ef6c00',**K); v.triad((-9,-6,0),1.8); v.show(); ax[1].set_title('2   Pull, same angle as the track',fontsize=17)
v=V3(ax[2],D,(-1,6,1),17.5,(1200,1300)); v.solid(env,BLU); v.solid(t2,'#90a4ae',.45); v.add(mesh(ball,.02,.1),'#ffb74d',.4); v.text((-7,11,-7),'cutter: ball',**K); v.text((-3,-3.6,-10),'cutter: track',**K); v.show(); ax[2].set_title('3   Combine: cut both out',fontsize=17)
v=V3(ax[3],D,(-4.8,-.5,4.5),8.8,(1200,1300)); v.solid(fl,BLU); v.triad((-9,-5,0),1.8); v.show(); ax[3].set_title('4   Fluid (quarter)',fontsize=17)
f.suptitle('Simplest way: one rectangle, one pull, two cuts',fontsize=21,weight='bold'); foot(f,'No circle, no trimming, no second block.'); save(f,'fluid_simple')
