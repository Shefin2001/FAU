"""Per-cell quality of a Fluent cas.h5: ICEM equiangle (1-skew), Fluent OQ, AR (centroid-face dist max/min), neighbour volume change.
usage: casq.py cas geom.npz out.npz"""
import h5py, numpy as np, sys
cas, geo, out = sys.argv[1:4]
h=h5py.File(cas,"r"); m=h["meshes/1"]
xyz=m["nodes/coords"][list(m["nodes/coords"].keys())[0]][()]
nn=m["faces/nodes/1/nnodes"][()].astype(np.int64); nodes=m["faces/nodes/1/nodes"][()].astype(np.int64)-1
g=np.load(geo); C=g["xc"].astype(np.float64); vol=g["vol"]; f0=g["f_c0"].astype(np.int64); f1=g["f_c1"].astype(np.int64); N=len(C)
nf=nn.size; off=np.concatenate([[0],np.cumsum(nn)]); fid=np.repeat(np.arange(nf),nn); P=xyz[nodes]
ne=nn>0
pc=np.zeros((nf,3)); np.add.at(pc,fid,P); pc/=np.maximum(nn,1)[:,None]
nxt=np.arange(len(nodes))+1; nxt[(off[1:]-1)[ne]]=off[:-1][ne]
prv=np.arange(len(nodes))-1; prv[off[:-1][ne]]=(off[1:]-1)[ne]
# face area vector + area-weighted centroid
tA=0.5*np.cross(P-pc[fid],P[nxt]-pc[fid]); A=np.zeros((nf,3)); np.add.at(A,fid,tA)
ta=np.linalg.norm(tA,axis=1); tc=(P+P[nxt]+pc[fid])/3; FC=np.zeros((nf,3)); np.add.at(FC,fid,ta[:,None]*tc); sa=np.zeros(nf); np.add.at(sa,fid,ta); FC/=np.maximum(sa,1e-300)[:,None]
# corner angles -> per-face equiangle (theta_e = 90 for quads, 60 tris)
a=P[prv]-P; b=P[nxt]-P
ang=np.degrees(np.arccos(np.clip((a*b).sum(1)/(np.linalg.norm(a,axis=1)*np.linalg.norm(b,axis=1)+1e-300),-1,1)))
amax=np.full(nf,-1.0); amin=np.full(nf,999.0); np.maximum.at(amax,fid,ang); np.minimum.at(amin,fid,ang)
te=np.where(nn==3,60.0,90.0)
fsk=np.maximum((amax-te)/(180-te),(te-amin)/te)
ok=(f0>=0)&ne; inter=ok&(f1>=0)
eq=np.ones(N); oq=np.ones(N); dmax=np.zeros(N); dmin=np.full(N,np.inf); vc=np.ones(N)
An=np.linalg.norm(A,axis=1)
for c,sgn,msk in ((f0,-1.0,ok),(f1,1.0,inter)):
    cc=c[msk]; Af=sgn*A[msk]; fv=FC[msk]-C[cc]
    np.minimum.at(eq,cc,1-fsk[msk])
    v1=(Af*fv).sum(1)/(An[msk]*np.linalg.norm(fv,axis=1)+1e-300)
    oth=np.where(sgn<0,f1,f0)[msk]
    cv=np.where((oth>=0)[:,None],C[np.maximum(oth,0)]-C[cc],fv)
    v2=(Af*cv).sum(1)/(An[msk]*np.linalg.norm(cv,axis=1)+1e-300)
    np.minimum.at(oq,cc,np.minimum(v1,v2))
    dn=np.abs((Af*fv).sum(1))/(An[msk]+1e-300)
    np.maximum.at(dmax,cc,dn); np.minimum.at(dmin,cc,dn)
    r=np.where(oth>=0,vol[np.maximum(oth,0)]/vol[cc],1.0); np.maximum.at(vc,cc,np.maximum(r,1/r))
ar=dmax/dmin
fang=np.minimum(amin,180-amax); an=np.full(N,999.0)
for c,msk in ((f0,ok),(f1,inter)): np.minimum.at(an,c[msk],fang[msk])
np.savez(out,eq=eq,oq=oq,ar=ar,vc=vc,an=an)
for nm,v,lo in (("equiangle",eq,True),("OQ",oq,True),("AR",ar,False),("volchange",vc,False)):
    print("%-10s min %.3f p01 %.3f p50 %.3f max %.3f"%(nm,v.min(),np.percentile(v,1),np.median(v),v.max()))
