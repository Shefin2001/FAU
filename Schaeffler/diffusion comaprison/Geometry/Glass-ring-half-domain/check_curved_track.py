import sys,math; sys.path.insert(0,'.')
src=open('check_draw_base.py',encoding='utf-8').read(); src=src[:src.index("q,d=build(); film")]; exec(src)
for A in(7.5,8.5):
    k,_=build(A=A); print(A,'per side: total',2*A,'deg, groove length',round(67.7*math.radians(2*A),2),'end x',round(67.7*math.sin(math.radians(A)),3),'rise',round(67.7*(1-math.cos(math.radians(A))),3),'fluid quarter',k.isValid(),len(k.Solids()),round(k.Volume(),3))
print('deg for 20 mm',math.degrees(20/67.7))
VV=cq.Vector; ze=math.sqrt(13.2**2-11.5**2); L=cq.Edge.makeLine; P=lambda z,y:VV(0,y,z)   # origin on the shoulder line
prof=[P(-ze,0),P(-10,0),P(-10,-5),P(10,-5),P(10,0),P(ze,0)]
w=cq.Wire.assembleEdges([L(a,b) for a,b in zip(prof[:-1],prof[1:])]+[cq.Edge.makeThreePointArc(P(ze,0),P(0,-1.7),P(-ze,0))])
def side(A,neg=True):
    s=cq.Solid.revolve(w,[],A,VV(0,66,0),VV(0,66,1)); return s if (s.Center().x<0)==neg else s.mirror('YZ')
a,b=side(8.5),side(8.5,False); tr=a.fuse(b).clean(); ball=cq.Solid.makeSphere(12.7,VV(0,11.002,0),VV(0,0,1),-90,90,360)
print('track',tr.isValid(),len(tr.Solids()),'gap',round(tr.distance(ball),6),tr.BoundingBox().xmin,tr.BoundingBox().xmax)
z=np.linspace(-ze,ze,80); y=11.5-np.sqrt(13.2**2-z**2); pz=np.r_[z,10,10,-10,-10]; py=np.r_[y,0,-5,-5,0]
face=pv.PolyData(np.array([(0,j,i) for i,j in zip(pz,py)]),np.r_[len(pz),np.arange(len(pz))]).triangulate(); edge=np.array([(0,j,i) for i,j in zip(np.r_[pz,pz[0]],np.r_[py,py[0]])])
D=(-1,.4,-.62); G='#b0bec5'
f,ax=F(3,(1,1.15,1.15))
v=V3(ax[0],D,(0,32,2),42,(1100,1300)); v.add(face,'#1e88e5'); v.lines([edge]); v.lines([np.array([(0,0,0),(0,66,0)])],'#6a1b9a',4); v.p.add_mesh(pv.Tube((0,66,0),(0,66,10),radius=.6),color=XC); t=np.radians(np.linspace(0,8.5,30)); v.lines([np.c_[-71*np.sin(t),66-71*np.cos(t),0*t-10]],'#ef6c00',6)
v.text((0,66,5),'3. Alt+click the RING AXIS\n(10 long, along z)',(.0,-.09),color=XC,weight='bold'); v.text((0,36,0),'1. line from the origin\nstraight up: 66',(.34,0),color='#6a1b9a',weight='bold'); v.text((0,-3.5,-3),'2. click the\nprofile (x = 0)',(-.02,.13),color='#0d47a1',weight='bold'); v.triad((-14,14,0),7); v.show(); ax[0].set_title('A   What to click',fontsize=17)
v=V3(ax[1],D,(-2,-1,0),14.5); v.solid(a,G); v.add(face,'#1e88e5'); v.lines([edge]); v.arrow((-1,3.2,-8),(-9,3.9,-8),'#ef6c00',r=.2); v.text((-4.5,5.3,-8),'towards −x: 8.5°',color='#ef6c00',weight='bold',fontsize=17); v.triad((-10,-12,0),3.5); v.show(); ax[1].set_title('B   First side',fontsize=17)
v=V3(ax[2],D,(0,6,0),21); v.solid(tr,G); v.add(mesh(ball,.02,.1),'#fb8c00'); v.show(); ax[2].set_title('C   Other side the same, ball at y = 11.002',fontsize=17)
f.suptitle('Curved track: pull the profile AROUND the ring axis, not along x',fontsize=20,weight='bold'); foot(f,'Numbers are for your origin (on the shoulder line). For 15° in total, type 7.5 instead of 8.5 on each side.'); save(f,'curved_track')
