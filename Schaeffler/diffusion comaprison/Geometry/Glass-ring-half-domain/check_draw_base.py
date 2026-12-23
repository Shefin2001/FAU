import sys,math,numpy as np; sys.path.insert(0,'.')
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt, pyvista as pv, cadquery as cq
from check_build import build
O=sys.argv[1]+'/'
XC,YC,ZC='#d32f2f','#2e7d32','#1565c0'   # SpaceClaim: X red, Y green, Z blue
BLU,GRN='#90caf9','#c8e6c9'
plt.rcParams.update({'font.size':13})
Cy=.498; R1,R2=13.2,12.5; ze=6.480; zt=6.2936
arc=lambda R,a,b:(R*np.sin(np.linspace(a,b,300)),Cy-R*np.cos(np.linspace(a,b,300)))
A1=math.asin(ze/R1); A2=math.asin(zt/R2)
def arrow(a,x0,y0,x1,y1,col,lw=3): a.annotate('',(x1,y1),(x0,y0),arrowprops=dict(arrowstyle='-|>,head_width=.35,head_length=.7',color=col,lw=lw,shrinkA=0,shrinkB=0))
def num(a,x,y,s,col): a.text(x,y,str(s),color='w',weight='bold',fontsize=13,ha='center',va='center',bbox=dict(boxstyle='circle,pad=.25',fc=col,ec='w'),zorder=20)
def triad2(a,x,y,l,fs=13):
    arrow(a,x,y,x+l,y,ZC); arrow(a,x,y,x,y+l,YC); a.text(x+l*1.08,y,'z',color=ZC,va='center',fontsize=fs,weight='bold'); a.text(x,y+l*1.08,'y',color=YC,ha='center',fontsize=fs,weight='bold')
def foot(f,s): f.text(.5,.015,s,ha='center',va='bottom',fontsize=14,bbox=dict(fc='#fff8e1',ec='#ffb300',boxstyle='round,pad=.5'))
# ---- 3D helper: VTK image + labels at projected points
def mesh(shape,tol=.004,ang=.05):
    v,t=shape.tessellate(tol,ang); return pv.PolyData(np.array([p.toTuple() for p in v]),np.c_[np.full(len(t),3),np.array(t)].ravel())
def edges(shape):
    return [np.array([p.toTuple() for p in e.positions(np.linspace(0,1,60))]) for e in shape.Edges()]
class V3:
    def __init__(s,a,d,focus,scale,size=(1500,1150)):
        s.a=a; s.p=pv.Plotter(off_screen=True,window_size=size); s.p.set_background('white'); s.p.enable_anti_aliasing('ssaa'); s.d=np.array(d,float); s.f=np.array(focus,float); s.sc=scale; s.size=size; s.lab=[]
    def add(s,m,c,o=1.): s.p.add_mesh(m,color=c,opacity=o,ambient=.45,diffuse=.6,specular=0)
    def solid(s,sh,c,o=1.,ed=True):
        s.add(mesh(sh),c,o)
        if ed: s.lines(edges(sh))
    def lines(s,E,c='black',w=3):
        for e in E: s.p.add_mesh(pv.lines_from_points(e),color=c,line_width=w)
    def arrow(s,a,b,c,r=.12):
        a,b=np.array(a,float),np.array(b,float); L=np.linalg.norm(b-a); s.p.add_mesh(pv.Arrow(a,b-a,scale=L,tip_length=min(.35,1.1*r/.12/L*1.),tip_radius=3*r/L,shaft_radius=r/L),color=c,ambient=.5)
    def text(s,p,t,off=(0,0),**k): s.lab.append((p,t,off,k))
    def show(s):
        n=s.d/np.linalg.norm(s.d); up=np.array([0,1.,0]); r=np.cross(-n,up); r/=np.linalg.norm(r); u=np.cross(r,-n)
        s.p.camera.position=s.f+n*200; s.p.camera.focal_point=s.f; s.p.camera.up=(0,1,0); s.p.enable_parallel_projection(); s.p.camera.parallel_scale=s.sc; s.p.reset_camera_clipping_range() if hasattr(s.p,'reset_camera_clipping_range') else s.p.renderer.ResetCameraClippingRange()
        im=s.p.screenshot(return_img=True); h,w=im.shape[:2]; s.a.imshow(im); s.a.axis('off'); px=lambda q:(w/2+np.dot(np.array(q,float)-s.f,r)*h/2/s.sc, h/2-np.dot(np.array(q,float)-s.f,u)*h/2/s.sc)
        for p,t,o,k in s.lab:
            x,y=px(p); k=dict(dict(fontsize=14,ha='center',va='center'),**k); tx=(x+o[0]*w,y-o[1]*h)
            if o!=(0,0): s.a.annotate(t,(x,y),tx,arrowprops=dict(arrowstyle='->',lw=1.5),**k)
            else: s.a.text(x,y,t,**k)
        s.p.close()
    def triad(s,o,l):
        for d,c,n in(((1,0,0),XC,'x'),((0,1,0),YC,'y'),((0,0,1),ZC,'z')):
            e=np.array(o)+l*np.array(d); s.arrow(o,e,c,r=l*.03); s.text(np.array(o)+1.17*l*np.array(d),n,color=c,weight='bold',fontsize=17)
F=lambda n=2,w=None:plt.subplots(1,n,figsize=(18,9),gridspec_kw=dict(width_ratios=w or [1]*n))
def save(f,n,b=.12): f.subplots_adjust(left=.03,right=.98,bottom=b,top=.88,wspace=.1); f.savefig(O+n+'.png',dpi=95); plt.close(f); print(n)
q,d=build(); film,block=d['film'],d['block']
half=q.fuse(q.mirror('YZ')).clean()
VIEW=(-1,.55,-.85)  # camera direction: from -x, above, from the symmetry side
# 1 plane
f,ax=F()
v=V3(ax[0],(-1,.6,.75),(0,0,1),9.5); v.triad((0,0,0),7); P=pv.Plane((0,0,0),(1,0,0),13,13); v.add(P,'#fff59d',.45); v.lines([np.array([(0,s*6.5,t*6.5) for s,t in((-1,-1),(-1,1),(1,1),(1,-1),(-1,-1))])],'#f9a825',5)
v.arrow((-9.5,0,0),(-4,0,0),'#6a1b9a',r=.22); v.text((-9.5,0,0),'look from −x\ntowards +x',(-.02,-.13),color='#6a1b9a',weight='bold'); v.text((0,-4.4,3.4),'sketch plane x = 0\n(contains y and z)',fontsize=14,weight='bold'); v.text((3.6,0,0),'click the red X axis',(.33,.02),color=XC,weight='bold'); v.show(); ax[0].set_title('Pick the plane x = 0',fontsize=16)
a=ax[1]; a.set_xlim(-5,12); a.set_ylim(-14,4); a.set_aspect('equal'); a.grid(color='#ddd'); a.set_xticks(range(-5,13)); a.set_yticks(range(-14,5)); a.tick_params(labelbottom=False,labelleft=False,length=0); triad2(a,0,0,3,17); a.plot(0,0,'ko',ms=11); a.text(-.4,-.4,'O = origin\n= ball centre',ha='right',va='top',fontsize=15)
a.text(6,-7,'We draw here:\nbelow and to the right of O\n(−y and +z)',ha='center',fontsize=16,color='#444'); a.set_title('Plan View: this is how it must look',fontsize=16); f.suptitle('STEP 1: sketch plane',fontsize=20,weight='bold')
foot(f,'Green y must point UP and blue z must point RIGHT. If z points left, you look from the wrong side: turn the view by 180° about y.'); save(f,'step1_plane')
# 2 lines
f,ax=F(2,(1,1.35)); a=ax[0]; a.plot([0,0],[0,Cy],color='#6a1b9a',lw=4); arrow(a,0,Cy,0,54.998,'#6a1b9a'); arrow(a,0,54.998,10,54.998,XC,4)
for x,y,t,k in((0,0,'O (0, 0)',dict(xytext=(-17,-7))),(0,Cy,'C (0, 0.498): zoom in,\nonly 0.498 above O',dict(xytext=(4,11))),(0,54.998,'A (0, 54.998)',dict(xytext=(-19,49)))): a.plot(x,y,'ko',ms=8); a.annotate(t,(x,y),arrowprops=dict(arrowstyle='->'),fontsize=14,va='center',**k)
num(a,-2.2,3.3,1,'#6a1b9a'); num(a,-2.2,30,2,'#6a1b9a'); num(a,5,57.5,3,XC); a.text(1.5,30,'54.5 up',fontsize=15,color='#6a1b9a',va='center'); a.text(11,55,'10 right\n= RING AXIS',color=XC,fontsize=15,va='center',weight='bold'); a.text(-3.8,3.3,'0.498 up',ha='right',va='center',color='#6a1b9a',fontsize=15)
triad2(a,-16,16,6); a.set_xlim(-22,33); a.set_ylim(-11,62); a.set_aspect('equal'); a.set_title('First: up from O (whole view)',fontsize=16); a.set_xticks([]);a.set_yticks([])
a=ax[1]; T='#00695c'; PT={'O':(0,0),'D':(0,-5.702),'E':(10,-5.702),'F':(10,-10.302),'G':(10,-11.002),'B':(0,-12.702)}
arrow(a,0,0,0,-5.702,'#999'); arrow(a,0,-5.702,10,-5.702,T); arrow(a,10,-5.702,10,-10.302,T); a.plot([10,10],[-10.302,-11.002],color=T,lw=3); arrow(a,0,-5.702,0,-12.702,T); arrow(a,10,-10.302,5,-10.302,'#ef6c00'); arrow(a,10,-11.002,5,-11.002,'#ef6c00')
for k,(x,y) in PT.items(): a.plot(x,y,'ko',ms=7); r=x>5; a.text(x+(.3 if r else -.3),y+(.12 if k=='F' else -.12 if k=='G' else 0)-(.1 if k=='G' else 0),f'{k} ({x:g}, {y:.3f})' if k!='O' else 'O (0, 0)',ha='left' if r else 'right',va='center',fontsize=14,weight='bold')
for x,y,s,t,c,ha,dx in((0,-2.9,4,'5.702 down','#777','left',.4),(5,-5.702,5,'10 right',T,'center',0),(10,-8,6,'4.6 down',T,'right',-.4),(10,-10.65,7,'0.7 down',T,'left',.45),(0,-9.2,8,'7 down (start again at D)',T,'left',.4),(7,-10.302,9,'5 left (start at F)','#ef6c00','center',0),(7,-11.002,10,'5 left (start at G)','#ef6c00','center',0)):
    num(a,x,y,s,c)
    if s==5: a.text(x,y+.42,t,color=c,ha='center',fontsize=15)
    elif s==9: a.text(x-.9,y+.38,t,color=c,ha='center',fontsize=15)
    elif s==10: a.text(x-.9,y-.75,t,color=c,ha='center',fontsize=15)
    elif s==7: a.annotate(t,(x,y),(x+.75,y-1.25),color=c,fontsize=15,va='center')
    else: a.text(x+dx,y,t,color=c,ha=ha,va='center',fontsize=15)
triad2(a,6.5,-3.4,1.3); a.set_xlim(-3.6,14.2); a.set_ylim(-13.5,.6); a.set_aspect('equal'); a.set_xticks([]);a.set_yticks([]); a.set_title('Then: down from O (zoomed in)',fontsize=16); f.suptitle('STEP 2: draw 10 straight lines, in this order (coordinates are z, y in mm)',fontsize=20,weight='bold')
foot(f,'Line tool: click the start point, move in the arrow direction, press the SPACE BAR, type the length, Enter. Esc ends a chain.'); save(f,'step2_lines')
# 3 circles + trim
def base(a,full=True):
    a.plot([0,0,10,10],[-12.702,-5.702,-5.702,-11.002],color='k',lw=2.5); a.plot([0,0],[-5.702,16.5],color='#999',lw=2)
    for y in(-10.302,-11.002): a.plot([5,10],[y,y],color='k',lw=2.5)
    for R,c in((R1,'k'),(R2,'#2e7d32')): t=np.linspace(0,2*np.pi,600); a.plot(R*np.sin(t),Cy-R*np.cos(t),color=c,lw=2.5)
    a.set_aspect('equal'); a.set_xticks([]); a.set_yticks([])
f,ax=F(3,(1,1,1.05)); a=ax[0]; base(a); a.plot(0,0,'ko',ms=7); a.plot(0,Cy,'o',color=XC,ms=9); a.annotate('centre of both\ncircles = C\n(NOT the origin)',(0,Cy),(-11,4),color=XC,fontsize=14,weight='bold',arrowprops=dict(arrowstyle='->',color=XC,lw=2)); a.plot(0,-12.702,'ko',ms=8); a.annotate('large circle Ø26.4:\nmust end exactly on B',(0,-12.702),(-13,-17.6),fontsize=14,arrowprops=dict(arrowstyle='->')); a.annotate('small circle\nØ25.0',(R2*math.sin(2.2),Cy-R2*math.cos(2.2)),(2.1,3),fontsize=14,color='#2e7d32',arrowprops=dict(arrowstyle='->',color='#2e7d32')); a.set_xlim(-14.5,14.5); a.set_ylim(-18,17); a.set_title('3a: draw two circles',fontsize=16)
def X(a,x,y,s,ms=17): a.plot(x,y,'x',color=XC,ms=ms,mew=5,zorder=15)
def XA(a,R,deg,s,dx,dy):
    x,y=R*math.sin(math.radians(deg)),Cy-R*math.cos(math.radians(deg)); X(a,x,y,s); num(a,x+dx,y+dy,s,XC)
a=ax[1]; base(a); XA(a,R1,115,1,1.6,.4); XA(a,R1,-80,2,-1.7,0); XA(a,R2,105,3,-1.7,.2); XA(a,R2,-100,4,1.7,0); a.add_patch(plt.Rectangle((4.3,-11.8),6.7,5.9,fill=False,ec='#ef6c00',lw=2.5,ls='--')); a.text(4,-14.6,'zoom: next picture',color='#ef6c00',fontsize=14); a.set_xlim(-16.5,16.5); a.set_ylim(-18,17); a.set_title('3b: Trim Away: click 4 large pieces',fontsize=16)
a=ax[2]; base(a); a.set_xlim(4.3,11); a.set_ylim(-11.8,-5.9); XA(a,R1,32.2,5,.05,-.0); XA(a,R1,42,6,0,0); XA(a,R2,41,7,0,0)
for t in list(a.texts): t.remove()
for R,deg,s,dx,dy in((R1,32.2,5,.42,.05),(R1,42,6,.42,-.1),(R2,41,7,-.4,.15)): num(a,R*math.sin(math.radians(deg))+dx,Cy-R*math.cos(math.radians(deg))+dy,s,XC)
X(a,5.4,-10.302,8); num(a,5.4,-9.95,8,XC); X(a,5.55,-11.002,9); num(a,5.55,-11.38,9,XC); a.set_title('3c: zoom in: click 5 small pieces',fontsize=16)
f.suptitle('STEP 3: two circles, then trim 9 pieces (red crosses)',fontsize=20,weight='bold'); foot(f,'Trim Away removes the piece under the mouse up to the next crossing. Wrong piece gone? Ctrl+Z.'); save(f,'step3_circles_trim')
# 4 result
f,a=plt.subplots(figsize=(15,9)); z1,y1=arc(R1,0,A1); z2,y2=arc(R2,0,A2); a.fill(np.r_[z1,10,10,z2[::-1]],np.r_[y1,-11.002,-10.302,y2[::-1]],fc=BLU,ec='k',lw=2.5); a.fill(np.r_[z2,10,10,0],np.r_[y2,-10.302,-5.702,-5.702],fc=GRN,ec='k',lw=2.5)
a.text(4.6,-8,'2  block under the ball\n(revolve 4.5°)',fontsize=19,ha='center',weight='bold'); a.text(8.2,-10.66,'1  oil film (revolve 15°)',fontsize=13,ha='center',va='center',weight='bold')
for x,y,h in((0,-5.702,'right'),(0,-12.002,'right'),(0,-12.702,'right'),(10,-5.702,'left'),(10,-10.302,'left'),(10,-11.002,'left')): a.plot(x,y,'ko'); a.text(x+(.2 if h=='left' else -.2),y,f'({x}, {y:.3f})',ha=h,va='center',fontsize=14)
for x,y,t in((ze,-11.002,(6.6,-12)),(zt,-10.302,(4.3,-9.5))): a.plot(x,y,'ko'); a.annotate(f'({x:.3f}, {y:.3f})',(x,y),t,fontsize=14,arrowprops=dict(arrowstyle='->'))
triad2(a,11,-8.6,1); a.set_xlim(-1.9,12.6); a.set_ylim(-13.2,-5.2); a.set_aspect('equal'); a.set_xticks([]);a.set_yticks([]); f.suptitle('STEP 4: check: exactly two closed regions are left (z, y in mm)',fontsize=20,weight='bold'); foot(f,'The guide lines above the regions and the ring axis stay in the sketch. Then leave the sketch (3D Mode): the regions become surfaces.'); save(f,'step4_regions')
# 5 pull
Rs=cq.Face.makeFromWires  # sketch faces for display
def face(kind):
    if kind==1: p=list(zip(np.r_[z1,10,10,z2[::-1]],np.r_[y1,-11.002,-10.302,y2[::-1]]))
    else: p=list(zip(np.r_[z2,10,10,0],np.r_[y2,-10.302,-5.702,-5.702]))
    m=pv.PolyData(np.array([(0,y,z) for z,y in p]),np.r_[len(p),np.arange(len(p))]).triangulate(); return m,np.array([(0,y,z) for z,y in p+p[:1]])
f,ax=F(3,(1,1.15,1.15))
v=V3(ax[0],(-1,.25,-.75),(-2,22,4),38,(1100,1300)); m,e=face(1); v.add(m,'#1e88e5'); v.lines([e]); m,e=face(2); v.add(m,GRN); v.lines([e]); v.lines([np.array([(0,0,0),(0,54.998,0)])],'#6a1b9a',3); v.p.add_mesh(pv.Tube((0,54.998,0),(0,54.998,10),radius=.45),color=XC)
t=np.radians(np.linspace(0,15,40)); v.lines([np.c_[-67.7*np.sin(t),54.998-67.7*np.cos(t),0*t]],'#ef6c00',5); v.text((0,54.998,5),'2. Alt+click the\nRING AXIS',(-.02,-.13),color=XC,weight='bold'); v.text((0,-10.66,8.2),'1. click\nregion 1',(-.27,.17),color='#1565c0',weight='bold'); v.text((-17.52,-10.4,0),'3. drag\ntowards −x',(.0,-.12),color='#ef6c00',weight='bold'); v.triad((-22,12,0),6); v.show(); ax[0].set_title('5a: Pull tool: what to click',fontsize=16)
v=V3(ax[1],VIEW,(-8.5,-9.5,5),9.3); v.solid(film,BLU); m,e=face(2); v.add(m,GRN); v.lines([e]); v.arrow((-5,-7.2,0),(-13,-6.2,0),'#ef6c00',r=.13); v.text((-9,-4.9,0),'15°',color='#ef6c00',weight='bold',fontsize=22); v.triad((-15,-14.6,0),2.6); v.show(); ax[1].set_title('5b: type 15, Enter → film',fontsize=16)
v=V3(ax[2],VIEW,(-8.5,-9.5,5),9.3); v.solid(film,BLU); v.solid(block,GRN); v.arrow((-1,-4.7,0),(-5.6,-4.4,0),'#ef6c00',r=.13); v.text((-3,-3.0,0),'4.5°',color='#ef6c00',weight='bold',fontsize=22); v.triad((-15,-14.6,0),2.6); v.show(); ax[2].set_title('5c: same with region 2, type 4.5 → block',fontsize=16)
f.suptitle('STEP 5: revolve both regions about the ring axis, towards −x',fontsize=20,weight='bold'); foot(f,'First hold the middle mouse button and turn the view, because −x points towards you in Plan View. Wrong side (+x)? Ctrl+Z and drag the other way.'); save(f,'step5_pull')
# 6 ball
f,ax=F(); sph=cq.Solid.makeSphere(12.7,cq.Vector(0,0,0),cq.Vector(0,0,1),-90,90,360)
v=V3(ax[0],VIEW,(-3,-2.5,2),17); v.solid(film,BLU); v.solid(block,GRN); v.add(mesh(sph,.02,.1),'#ffb74d',.45); v.p.add_mesh(pv.Sphere(.35,(0,0,0)),color='black'); v.text((0,0,0),'click the ORIGIN,\nradius 12.7 (Ø25.4)',(-.2,.13),weight='bold',fontsize=15); v.triad((-15,-15.5,0),4); v.show(); ax[0].set_title('6a: Design → Sphere, option Cut',fontsize=16)
v=V3(ax[1],VIEW,(-8.5,-9.5,5),9.3); v.solid(q,'#cfd8dc'); v.add(mesh([k for k in q.Faces() if k.geomType()=='SPHERE'][0]),'#fb8c00'); v.text((-3.2,-9.6,7.7),'ball face\nmeasure: radius 12.7',(.0,.27),weight='bold',fontsize=15); v.triad((-15,-14.6,0),2.6); v.show(); ax[1].set_title('6b: result: the QUARTER (volume 132.141 mm³)',fontsize=16)
f.suptitle('STEP 6: cut the ball out of the block',fontsize=20,weight='bold'); foot(f,'The ball just misses the track: the gap at the lowest point is 0.002 mm. Save this quarter for ICEM.'); save(f,'step6_ball')
# 7 names
def name(fc):
    b=fc.BoundingBox(); g=fc.geomType()
    if g=='SPHERE': return 'BALL'
    if g in('TORUS','CYLINDER'): return 'TRACK' if b.xmax>-1 else 'FRONT-TOP'
    if b.zmax<1e-6: return 'SYMMETRY-PLANE'
    if b.zmin>9.999: return 'SIDE'
    if b.xmin>-1e-6: return 'SYM-PLANE-YZ'
    return 'FRONT-INLET' if b.xmin<-15 else 'BALL-FRONT-PERIODIC-FACE'
COL={'BALL':'#fb8c00','TRACK':'#90a4ae','FRONT-TOP':'#66bb6a','SYMMETRY-PLANE':'#e53935','SIDE':'#ab47bc','SYM-PLANE-YZ':'#fdd835','FRONT-INLET':'#42a5f5','BALL-FRONT-PERIODIC-FACE':'#00acc1'}
def named(v,sh):
    for fc in sh.Faces(): v.add(mesh(fc),COL[name(fc)])
    v.lines(edges(sh))
f,ax=F(3); K=dict(fontsize=13,weight='bold')
v=V3(ax[0],(-1,.7,-.9),(-8.5,-9.5,5),10.5,(1300,1300)); named(v,q)
for p,t,o in(((-2,-11.2,4.5),'BALL',(.0,.0)),((-12,-10,3),'FRONT-TOP\n(2 faces)',(0,0)),((-17.35,-10.5,2.2),'FRONT-INLET',(.08,-.27)),((-9,-11.75,0),'SYMMETRY-PLANE\n(z = 0)',(-.08,-.2)),((-5.12,-8.9,9.1),'BALL-FRONT-\nPERIODIC-FACE',(-.05,.27))): v.text(p,t,o,**K)
v.triad((-14,-17.2,0),2.2); v.show(); ax[0].set_title('from the inlet and symmetry side',fontsize=15)
v=V3(ax[1],(1,.6,.9),(-8.5,-9.5,5),10.5,(1300,1300)); named(v,q); 
for p,t,o in(((-2.6,-7.7,10),'SIDE\n(z = 10)',(-.17,.2)),((0,-9.6,9),'SYM-PLANE-YZ\n(x = 0, quarter only)',(.0,-.27))): v.text(p,t,o,**K)
v.triad((-15,-15,8),2.5); v.show(); ax[1].set_title('from the side opening and x = 0',fontsize=15)
v=V3(ax[2],(-.6,-1,-.5),(-8.5,-9.5,5),10.5,(1300,1300)); named(v,q); v.text((-8,-12.2,4.2),'TRACK\n(groove +\nshoulder)',color='w',**K); v.show(); ax[2].set_title('from below',fontsize=15)
f.suptitle('STEP 7: name the faces (select the face, Ctrl+G, type the name)',fontsize=20,weight='bold'); foot(f,'Click the named face from the matching view. TRACK and FRONT-TOP have two faces each: select both with Ctrl, then Ctrl+G.'); save(f,'step7_names')
# 8 mirror
f,ax=F(); D8=(-.45,.75,-1)
v=V3(ax[0],D8,(-3,-9.5,5),13); v.solid(q,BLU); v.add(pv.Plane((0,-8.5,5),(1,0,0),14,12),'#fff59d',.6); v.arrow((3,-9,5),(11,-9,5),'#ef6c00',r=.2); v.text((0,-3.2,5),'mirror face x = 0',(.12,.1),weight='bold',fontsize=15); v.text((8,-6.6,5),'copy goes to +x',color='#ef6c00',weight='bold',fontsize=15); v.triad((-13,-17,0),3.4); v.show(); ax[0].set_title('8a: Mirror tool, click the x = 0 face, then the solid',fontsize=16)
v=V3(ax[1],(1,.75,-.75),(0,-9.5,5),14.5); R8={'ball':'#fb8c00','top':'#66bb6a','per':'#00acc1','out':'#42a5f5'}
for fc in half.Faces():
    b=fc.BoundingBox(); g=fc.geomType(); c='#cfd8dc'
    if g=='SPHERE': c=R8['ball']
    elif g=='PLANE' and b.zmax-b.zmin>5 and b.xmin>0: c=R8['out'] if b.xmax>15 else R8['per']
    elif g in('TORUS','CYLINDER') and b.xmin>3: c=R8['top']
    v.add(mesh(fc),c)
v.lines(edges(half)); v.text((11,-10,3),'REAR-TOP\n(2 faces)',weight='bold'); v.text((17.3,-10.4,2.5),'REAR-OUTLET',(.02,-.24),weight='bold'); v.text((5.1,-8.9,9.1),'BALL-REAR-\nPERIODIC-FACE',(.12,.2),weight='bold'); v.triad((-3,-20,0),3.2); v.show(); ax[1].set_title('8b: result: the HALF domain, seen from +x (volume 264.283 mm³)',fontsize=16)
f.suptitle('STEP 8: mirror at x = 0 and name the rear faces',fontsize=20,weight='bold'); foot(f,'Options: "Merge mirrored objects" ON, "Create mirror relationships" OFF. The result must be 1 solid from x = −17.522 to +17.522.'); save(f,'step8_mirror')
