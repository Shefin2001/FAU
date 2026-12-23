# solids-first method: glass track + ball, then envelope (film + block) minus ball
import sys; sys.path.insert(0,'.')
import cadquery as cq, math
from check_build import build
V=cq.Vector
q,d=build(); film,block=d['film'],d['block']
def glass(A=15.0):
    yc=12.702; P=lambda z,y:V(0,y,z); ze=6.479969135728965; a=math.asin(ze/13.2)
    arc=cq.Edge.makeThreePointArc(P(0,-yc),P(13.2*math.sin(a/2),.498-13.2*math.cos(a/2)),P(ze,-11.002)); L=cq.Edge.makeLine
    w=cq.Wire.assembleEdges([arc,L(P(ze,-11.002),P(10,-11.002)),L(P(10,-11.002),P(10,-16.002)),L(P(10,-16.002),P(0,-16.002)),L(P(0,-16.002),P(0,-yc))])
    s=cq.Solid.revolve(w,[],A,V(0,54.998,0),V(0,54.998,1)); return s.mirror('YZ') if s.Center().x>0 else s
track=glass(); ball=cq.Solid.makeSphere(12.7,V(0,0,0),V(0,0,1),-90,90,360)
if __name__=='__main__':
    env=film.fuse(block); fl=env.cut(ball)
    print('track',track.isValid(),round(track.Volume(),3),'ball',round(ball.Volume(),3),'envelope',round(env.Volume(),3),len(env.Solids()))
    print('fluid',fl.isValid(),len(fl.Solids()),round(fl.Volume(),4),'overlap fluid/track',fl.intersect(track).Volume(),'fluid/ball',fl.intersect(ball).Volume(),'track/ball',track.intersect(ball).Volume(),'gap',round(track.distance(ball),6))
    print('removed piece',round(env.intersect(ball).Volume(),3),len(env.intersect(ball).Solids()))
    print('naive fuse track+film solids:',len(track.fuse(film).Solids()))
    b=track.BoundingBox(); print([round(x,3) for x in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)])
