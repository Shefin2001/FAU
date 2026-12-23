import cadquery as cq, math, sys
V=cq.Vector
def build(H=0.7,YB=7.0,Z=10.0,A=15.0,B=4.5,gap=0.002,Rg=13.2,Rb=12.7,RT=67.7,YS=1.7):
    yc=gap+Rb
    ze=math.sqrt(Rg**2-(Rg-YS)**2); Rt=Rg-H; yt=YS+H; zt=math.sqrt(Rt**2-(Rg-yt)**2)
    P=lambda z,y:V(0,y-yc,z)  # origin = ball centre; y below is measured from the groove bottom
    g=lambda R,a:P(R*math.sin(a),Rg-R*math.cos(a))
    a1=math.asin(ze/Rg); a2=math.asin(zt/Rt)
    L=cq.Edge.makeLine; ARC=cq.Edge.makeThreePointArc
    bot=[ARC(P(0,0),g(Rg,a1/2),P(ze,YS)),L(P(ze,YS),P(Z,YS))]
    top=[ARC(P(0,H),g(Rt,a2/2),P(zt,yt)),L(P(zt,yt),P(Z,yt))]
    F=cq.Wire.assembleEdges(bot+[L(P(Z,YS),P(Z,yt)),top[1],top[0],L(P(0,H),P(0,0))])
    U=cq.Wire.assembleEdges(top+[L(P(Z,yt),P(Z,YB)),L(P(Z,YB),P(0,YB)),L(P(0,YB),P(0,H))])
    ax=(V(0,RT-yc,0),V(0,RT-yc,1))
    f=cq.Solid.revolve(F,[],A,*ax); u=cq.Solid.revolve(U,[],B,*ax)
    if f.Center().x>0: 
        f=f.mirror('YZ');u=u.mirror('YZ')
    s=cq.Solid.makeSphere(Rb,V(0,0,0),V(0,0,1),-90,90,360)
    q=f.fuse(u); q=q.cut(s)
    return q,dict(ze=ze,zt=zt,yt=yt,yc=yc,film=f,block=u)
if __name__=='__main__':
    q,d=build(); print(d); print('solids',len(q.Solids()),'valid',q.isValid(),'vol',q.Volume())
    for fc in q.Faces():
        b=fc.BoundingBox(); print(f"{fc.geomType():10s} A={fc.Area():9.4f} x[{b.xmin:.3f},{b.xmax:.3f}] y[{b.ymin:.3f},{b.ymax:.3f}] z[{b.zmin:.3f},{b.zmax:.3f}]")
    h=q.fuse(q.mirror('YZ')).clean(); print('half: solids',len(h.Solids()),'valid',h.isValid(),'vol',h.Volume(),'faces',len(h.Faces())); b=h.BoundingBox(); print(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)
    for v in q.Vertices(): print('V',tuple(round(c,4) for c in v.toTuple()))
