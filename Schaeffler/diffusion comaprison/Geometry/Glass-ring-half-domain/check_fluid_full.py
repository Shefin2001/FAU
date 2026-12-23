import sys,math; sys.path.insert(0,'.')
c=open('check_curved_track.py',encoding='utf-8').read(); exec(c[:c.index("z=np.linspace(-ze,ze,80)")])
w2=cq.Wire.makePolygon([P(-10,.7),P(10,.7),P(10,-3),P(-10,-3)],close=True)
def rv(A,neg): s=cq.Solid.revolve(w2,[],A,VV(0,66,0),VV(0,66,1)); return s if (s.Center().x<0)==neg else s.mirror('YZ')
bx=lambda *a:cq.Solid.makeBox(a[1]-a[0],40,a[3]-a[2],VV(a[0],-20,a[2])); res={}
for A in(8.5,7.5):
    env=rv(A,True).fuse(rv(A,False)).clean(); t2=side(A).fuse(side(A,False)).clean(); full=env.cut(t2).cut(ball); hf=full.intersect(bx(-30,30,0,30)); qt=hf.intersect(bx(-30,0,0,30)); res[A]=(env,t2,full,hf,qt)
    for n,s in(('block',env),('full',full),('half z>=0',hf),('quarter x<=0',qt)): print(A,n,s.isValid(),len(s.Solids()),round(s.Volume(),3),'faces',len(s.Faces()))
env,t2,full,hf,qt=res[8.5]; D=(-1,.6,-.85); K=dict(weight='bold',fontsize=15)
f,ax=plt.subplots(2,3,figsize=(20,14)); ax=ax.ravel(); a=ax[0]; TT='#00695c'
pp=[(0,0),(0,.7),(10,.7),(10,-3),(-10,-3),(-10,.7),(0,.7)]; a.fill([-10,10,10,-10],[.7,.7,-3,-3],fc=BLU)
for i,((p,q),t,o) in enumerate(zip(zip(pp[:-1],pp[1:]),['0.7 up','10 right','3.7 down','20 left','3.7 up','10 right'],[(-1.9,-.7),(0,1.1),(-2.9,0),(0,-1.2),(2.4,0),(0,1.1)]),1): arrow(a,*p,*q,TT if i>1 else '#777'); m=((p[0]+q[0])/2,(p[1]+q[1])/2); num(a,*m,i,TT if i>1 else '#777'); a.text(m[0]+o[0],m[1]+o[1],t,color=TT if i>1 else '#777',fontsize=15,ha='center',va='center')
a.plot(0,0,'ko',ms=8); a.text(.5,-.75,'O = origin',va='center',fontsize=14,weight='bold'); triad2(a,-1,4,2.4); a.set_xlim(-11.5,11.5); a.set_ylim(-8,9); a.set_aspect('equal'); a.axis('off'); a.set_title('1   Full rectangle on x = 0',fontsize=17)
v=V3(ax[1],D,(0,0,0),12.5); v.solid(env,BLU); v.lines([np.array([(0,j,i) for i,j in((-10,.7),(10,.7),(10,-3),(-10,-3),(-10,.7))])],'#0d47a1',6); v.arrow((-1.5,3,-4),(-7,3.4,-4),'#ef6c00',r=.2); v.arrow((1.5,3,-4),(7,3.4,-4),'#ef6c00',r=.2); v.text((-4.5,4.9,-4),'−x',color='#ef6c00',weight='bold',fontsize=19); v.text((4.5,4.9,-4),'+x',color='#ef6c00',weight='bold',fontsize=19); v.triad((-9,-8.5,-3),2.8); v.show(); ax[1].set_title('2   Pull to both sides of the ring axis plane',fontsize=17) if False else ax[1].set_title('2   Pull around the ring axis: −x, then +x',fontsize=17)
v=V3(ax[2],D,(0,6,0),21); v.solid(env,BLU); v.solid(t2,'#90a4ae',.45); v.add(mesh(ball,.02,.1),'#ffb74d',.4); v.text((0,12,0),'cutter: ball',**K); v.text((-7,-4.5,-9),'cutter: track',**K); v.show(); ax[2].set_title('3   Combine: cut both out',fontsize=17)
v=V3(ax[3],D,(0,0,0),12.5); v.solid(full,BLU); v.triad((-9,-7.5,-3),2.8); v.show(); ax[3].set_title('4   FULL fluid',fontsize=17)
v=V3(ax[4],D,(0,0,0),12.5); v.solid(hf,BLU); v.solid(full.intersect(bx(-30,30,-30,0)).translate(VV(0,0,-3.5)),'#ef9a9a',.35); v.text((-2,.6,-10),'delete (z < 0)',color='#c62828',**K); v.text((-7,1.6,6),'keep',**K); v.show(); ax[4].set_title('5   Split at z = 0 → HALF',fontsize=17)
v=V3(ax[5],D,(0,0,0),12.5); v.solid(qt,BLU); v.solid(hf.intersect(bx(0,30,0,30)).translate(VV(3,0,0)),'#ef9a9a',.35); v.text((9,2.6,7),'delete (x > 0)',color='#c62828',**K); v.text((-7,1.6,6),'keep',**K); v.show(); ax[5].set_title('6   Split at x = 0 → QUARTER (for ICEM)',fontsize=17)
f.suptitle('Full geometry first, then cut it',fontsize=21,weight='bold'); f.subplots_adjust(left=.02,right=.99,bottom=.02,top=.91,wspace=.05,hspace=.1); f.savefig('out/fluid_full_then_cut.png',dpi=88)
