import cadquery as c
from pathlib import Path
a=c.importers.importStep('Keychain-assembly.step').val()
q=c.importers.importStep('Button-N.step').val()
c.Compound.makeCompound([a,q]).exportStep('Rev'+Path.cwd().name[-1]+'-with-button.step')
ss=a.Solids()
for j,t in enumerate(ss):
 b=t.BoundingBox()
 if abs(b.xlen-20.5)<.01 and abs(b.ylen-30.5)<.02:
  print('plate',j,min(t.distance(u) for k,u in enumerate(ss) if k!=j and u.BoundingBox().zmin>-2.35 and u.BoundingBox().zmin<0))
 if max(b.xlen,b.ylen)>2.15 or b.zmin>=0:continue
 for k,u in enumerate(ss):
  if k==j or u.BoundingBox().zmin>=0:continue
  if b.isOut(u.BoundingBox()) if hasattr(b,'isOut') else False:continue
  if not b.wrapped.IsOut(u.BoundingBox().wrapped) and t.intersect(u).Volume()>0.00001:print('overlap',j,k,b.center,u.BoundingBox().center)
