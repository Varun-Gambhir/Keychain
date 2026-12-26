exec(open('../RevN/fit.py').read().split('cap=read')[0])
import cadquery as c
def mesh(s):
 v,t=s.tessellate(.002,.05)
 p=np.array([a.toTuple() for a in v]).round(6)
 v,i=np.unique(p,axis=0,return_inverse=True)
 return M(m.Mesh(v.astype("f"),i.reshape(-1)[np.array(t)].astype("uint32")))
a=c.importers.importStep('Keychain-assembly.step').val()
q=c.importers.importStep('../RevN/Button-N.step').val()
c.Compound.makeCompound([a,q]).exportStep('RevR-with-button.step')
ss=a.Solids()
for j,t in enumerate(ss):
 b=t.BoundingBox()
 if b.ymin<-30 and b.xmin<17 and b.xmax>4 and b.zmin<0:
  mm=mesh(t.translate((-17.7,20.5,0)))
  print(j,np.round(mm.bounding_box(),3),mm.status(),*[round(mm.min_gap(h,5),4) for h in (front,back)],[(mm^h).volume() for h in (front,back)])
  for k,u in enumerate(ss):
   if j!=k and u.BoundingBox().ymin<-25 and u.BoundingBox().ymax>-41:
    v=t.intersect(u).Volume()
    if v>1e-5:print('intersection',j,k,v)
