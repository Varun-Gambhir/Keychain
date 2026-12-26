import cadquery as c
from pathlib import Path as P
for v in 'UV':
 a=c.importers.importStep(str(P('../Rev'+v+'/Keychain-assembly.step'))).val().Solids()
 print(v,'solids',len(a))
 for j,t in enumerate(a):
  b=t.BoundingBox()
  if b.zmin>=-.001 or b.zmax>.001 or b.xlen>30:continue
  for k,u in enumerate(a[:j]):
   f=u.BoundingBox()
   if f.zmin>=-.001 or f.zmax>.001 or f.xlen>30 or b.wrapped.IsOut(f.wrapped):continue
   vol=t.intersect(u).Volume()
   if vol>1e-5:print('overlap',j,k,b.center,f.center,vol)
  if 21<b.center.x<28 and -15<b.center.y<-8 and b.zmin<-1:
   print('LDO',j,b.center,b.zmin,b.zmax)
