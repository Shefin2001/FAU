import sys,os
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
s=open(os.path.join(HERE,'check_draw_base.py'),encoding='utf-8').read()
M=["# 1 plane","# 2 lines","# 3 circles + trim","# 4 result","# 5 pull","# 6 ball","# 7 names","# 8 mirror"]
I=[s.index(m) for m in M]+[len(s)]; PARTS=[s[:I[0]]]+[s[I[k]:I[k+1]] for k in range(8)]
def rep(t,*ab):
    for a,b in ab:
        assert a in t,a; t=t.replace(a,b)
    return t
exec(PARTS[0])
from check_solids import track
BALLM=lambda:mesh(cq.Solid.makeSphere(12.7,cq.Vector(0,0,0),cq.Vector(0,0,1),-90,90,360),.02,.1)
GLS='#b0bec5'; YB=-16.002
# --- 1 ball
f,ax=F()
v=V3(ax[0],(-1,.45,-.7),(0,0,0),20); v.add(BALLM(),'#ffb74d',.55); v.p.add_mesh(pv.Sphere(.4,(0,0,0)),color='black'); v.triad((0,0,0),16); v.text((0,0,0),'click the ORIGIN',(.2,-.2),weight='bold',fontsize=16); v.show(); ax[0].set_title('1a: Design → Sphere, option NO MERGE',fontsize=16)
v=V3(ax[1],(-1,.0001,0),(0,0,0),20); v.add(BALLM(),'#ffb74d',1); v.lines([np.array([(-20,-12.7,0),(-20,12.7,0)])],'#0d47a1',5); v.text((-20,3,0),'diameter 25.4\n(radius 12.7)',(.16,0) if False else (0,0),fontsize=17,weight='bold',color='#0d47a1',bbox=dict(fc='w',ec='none',alpha=.8)); v.show(); ax[1].set_title('1b: measure it, then hide it for the sketch',fontsize=16)
f.suptitle('STEP 1: the ball',fontsize=20,weight='bold'); foot(f,'If the measured radius is 25.4 or 6.35, SpaceClaim read your number differently: undo and type the other value.'); save(f,'step1_ball')
# --- 2 plane
exec(rep(PARTS[1],('STEP 1: sketch plane','STEP 2: sketch plane'),("'step1_plane'","'step2_plane'")))
# --- 3 lines
exec(rep(PARTS[2],("STEP 2: draw 10 straight lines","STEP 3: draw 13 straight lines"),("'step2_lines'","'step3_lines'"),
 ("'B':(0,-12.702)}","'B':(0,-12.702),'H':(0,YB),'I':(10,YB)}"),
 ("arrow(a,10,-10.302,5,-10.302,'#ef6c00')","arrow(a,0,-12.702,0,YB,GX); arrow(a,0,YB,10,YB,GX); arrow(a,10,YB,10,-11.002,GX); arrow(a,10,-10.302,5,-10.302,'#ef6c00')"),
 ("T='#00695c'","T='#00695c'; GX='#546e7a'"),
 ("(7,-11.002,10,'5 left (start at G)','#ef6c00','center',0)","(7,-11.002,10,'5 left (start at G)','#ef6c00','center',0),(0,-14.35,11,'3.3 down (start at B)',GX,'left',.4),(5,YB,12,'10 right',GX,'center',0),(10,-13.8,13,'5 up, ends on G',GX,'right',-.4)"),
 ("if s==5:","if s in(5,12):"),("a.set_xlim(-3.6,14.2); a.set_ylim(-13.5,.6)","a.set_xlim(-4.6,15); a.set_ylim(-16.7,.6)")))
# --- 4 circles, trim
exec(rep(PARTS[3],("STEP 3: two circles","STEP 4: two circles"),("'3a:","'4a:"),("'3b:","'4b:"),("'3c:","'4c:"),("'step3_circles_trim'","'step4_circles_trim'"),
 ("def base(a,full=True):","def base(a,full=True):\n    a.plot([0,0,10,10],[-12.702,-16.002,-16.002,-11.002],color='#546e7a',lw=2.5)"),
 ("(0,-12.702),(-13,-17.6)","(0,-12.702),(-13.8,-17.4)"),("a.text(4,-14.6,'zoom: next picture'","a.text(-15,-17,'orange box:\\nzoom, next picture'")))
# --- 5 regions
exec(rep(PARTS[4],("STEP 4: check: exactly two closed regions are left","STEP 5: check: exactly THREE closed regions are left"),("'step4_regions'","'step5_regions'"),
 ("a.text(4.6,-8,","a.fill(np.r_[z1,10,10,0],np.r_[y1,-11.002,YB,YB],fc=GLS,ec='k',lw=2.5); a.text(5,-14.3,'3  glass = TRACK\\n(revolve 15°)',fontsize=17,ha='center',weight='bold')\na.text(4.6,-8,"),
 ("(0,-12.702,'right'),","(0,-12.702,'right'),(0,YB,'right'),(10,YB,'left'),"),("t,fontsize=14,arrowprops","t,fontsize=14,zorder=9,arrowprops"),("(6.6,-12)","(6.6,-12.2)"),("a.set_xlim(-1.9,12.6); a.set_ylim(-13.2,-5.2)","a.set_xlim(-2.6,13); a.set_ylim(-16.5,-5.2)"),("a.text(8.2,-10.66,'1  oil film (revolve 15°)',fontsize=13","a.text(8.2,-10.66,'1  film (revolve 15°)',fontsize=13")))
# --- helpers: sketch faces
g=PARTS[5]; exec(g[g.index("def face(kind):"):g.index("f,ax=F(3")])
def face3():
    p=list(zip(np.r_[z1,10,10,0],np.r_[y1,-11.002,YB,YB])); return pv.PolyData(np.array([(0,y,z) for z,y in p]),np.r_[len(p),np.arange(len(p))]).triangulate(),np.array([(0,y,z) for z,y in p+p[:1]])
# --- 6 track
f,ax=F(3,(1,1.15,1.15))
v=V3(ax[0],(-1,.25,-.75),(-2,20,4),40,(1100,1300))
for (m,e),c in((face3(),'#546e7a'),(face(1),BLU),(face(2),GRN)): v.add(m,c); v.lines([e])
v.lines([np.array([(0,0,0),(0,54.998,0)])],'#6a1b9a',3); v.p.add_mesh(pv.Tube((0,54.998,0),(0,54.998,10),radius=.45),color=XC); t=np.radians(np.linspace(0,15,40)); v.lines([np.c_[-71*np.sin(t),54.998-71*np.cos(t),0*t]],'#ef6c00',5)
v.text((0,54.998,5),'2. Alt+click the\nRING AXIS',(-.02,-.13),color=XC,weight='bold'); v.text((0,-14,6),'1. click\nregion 3',(-.27,.17),color='#37474f',weight='bold'); v.text((-18.3,-13.4,0),'3. drag\ntowards −x',(.0,-.1),color='#ef6c00',weight='bold'); v.triad((-22,12,0),6); v.show(); ax[0].set_title('6a: Pull, option NO MERGE',fontsize=16)
v=V3(ax[1],VIEW,(-8.5,-10.5,5),10.5); v.solid(track,GLS); 
for k in(1,2): m,e=face(k); v.add(m,(BLU,GRN)[k-1]); v.lines([e])
v.arrow((-5,-7.7,0),(-13,-6.5,0),'#ef6c00',r=.13); v.text((-9,-5.2,0),'15°',color='#ef6c00',weight='bold',fontsize=22); v.triad((-15,-17.6,0),2.6); v.show(); ax[1].set_title('6b: type 15, Enter → glass TRACK',fontsize=16)
v=V3(ax[2],VIEW,(-3,-3,2),18.5); v.solid(track,GLS); v.add(BALLM(),'#fb8c00'); v.show(); ax[2].set_title('6c: with the ball shown again',fontsize=16)
f.suptitle('STEP 6: the track (glass)',fontsize=20,weight='bold'); foot(f,'Turn the view with the middle mouse button first: −x points towards you in Plan View. Only 0.002 mm is left between ball and track.'); save(f,'step6_track')
# --- 7 gap
f,ax=F(2); 
v=V3(ax[0],VIEW,(-8.5,-10.5,5),10.5); v.solid(track,GLS); v.solid(film,BLU); m,e=face(2); v.add(m,GRN); v.lines([e]); v.arrow((-5,-7.2,0),(-13,-6.0,0),'#ef6c00',r=.13); v.text((-9,-4.9,0),'15°',color='#ef6c00',weight='bold',fontsize=22); v.text((-13,-9.6,4),'film',weight='bold',fontsize=18); v.text((-10,-14.3,0),'track',weight='bold',fontsize=18); v.triad((-15,-18.2,0),2.6); v.show(); ax[0].set_title('7a: region 1: same axis, −x, 15°, NO MERGE',fontsize=16)
v=V3(ax[1],VIEW,(-8.5,-10.5,5),10.5); v.solid(track,GLS); v.solid(film,BLU); v.solid(block,GRN); v.arrow((-1,-4.7,0),(-5.6,-4.4,0),'#ef6c00',r=.13); v.text((-3,-3.0,0),'4.5°',color='#ef6c00',weight='bold',fontsize=22); v.text((-13,-9.6,4),'film',weight='bold',fontsize=18); v.text((-5.2,-8.3,4.6),'block',weight='bold',fontsize=18); v.triad((-15,-18.2,0),2.6); v.show(); ax[1].set_title('7b: region 2: same axis, −x, 4.5°, NO MERGE',fontsize=16)
f.suptitle('STEP 7: pull the gap = fluid (still without the ball cut out)',fontsize=20,weight='bold'); foot(f,'NO MERGE is essential: film and glass touch, so SpaceClaim could otherwise fuse them into one solid. You need 4 solids: ball, track, film, block.'); save(f,'step7_gap')
# --- 8 combine
f,ax=F(3); env=film.fuse(block); K=dict(weight='bold',fontsize=15)
v=V3(ax[0],VIEW,(-8.5,-9.5,5),10.5,(1300,1300)); v.solid(film,BLU); v.solid(block,GRN); v.text((-13,-10,4),'1. click film',**K); v.text((-5.2,-8.3,4.6),'2. Ctrl+click\nblock',**K); v.triad((-15,-15.6,0),2.4); v.show(); ax[0].set_title('8a: Combine: MERGE film + block',fontsize=16)
v=V3(ax[1],VIEW,(-3,-2.5,2),17.5,(1300,1300)); v.solid(q,BLU); v.add(BALLM(),'#ffb74d',.3); v.text((-14,-10,4),'1. click fluid',(.05,-.1),**K); v.text((-7,6,-3),'2. click ball\n(cutter)',**K); v.text((-3,-8,2),'3. click the red piece\ninside the ball: deleted',(-.02,-.36),color='#c62828',**K)
v.solid(env.intersect(cq.Solid.makeSphere(12.66,cq.Vector(0,0,0),cq.Vector(0,0,1),-90,90,360)),'#e53935'); v.show(); ax[1].set_title('8b: Combine: CUT, option KEEP CUTTER',fontsize=16)
v=V3(ax[2],VIEW,(-8.5,-10.5,5),10.5,(1300,1300)); v.solid(track,GLS); v.solid(q,BLU); v.triad((-15,-17.6,0),2.4); v.text((-13,-10,4),'FLUID',**K); v.text((-10,-14.3,0),'track',**K); v.show(); ax[2].set_title('8c: result: fluid 132.141 mm³ (ball hidden)',fontsize=16)
f.suptitle('STEP 8: merge the fluid, then cut the ball out of it',fontsize=20,weight='bold'); foot(f,'Measure the fluid: 1 solid, 132.141 mm³. The ball and the track must still exist as their own solids.'); save(f,'step8_cut_ball')
# --- 9 names, 10 mirror
exec(rep(PARTS[7],("STEP 7: name the faces","STEP 9: hide ball and track, name the FLUID faces"),("'step7_names'","'step9_names'")))
exec(rep(PARTS[8],("STEP 8: mirror at x = 0","STEP 10: mirror the FLUID at x = 0"),("'step8_mirror'","'step10_mirror'"),("8a: Mirror tool, click the x = 0 face, then the solid","10a: Mirror, click the x = 0 face, Mirror Body, fluid"),("8b: result","10b: result")))
