import cadquery as c
from pathlib import Path
a=c.importers.importStep('../RevW/RevW-with-button.step').val()
kept=[];removed=[]
for s in a.Solids():
 b=s.BoundingBox()
 if 28.6<b.xmin and b.xmax<31.3 and 14<-b.ymax and -b.ymin<19.3 and b.zmin<-4:
  removed.append(s)
 else:kept.append(s)
assert len(removed)==3,len(removed)
for y in [-18,-15.46]:
 kept.append(c.Solid.makeCylinder(.22,1.95,(29.95,y,-.5),(0,0,1)))
kept.append(c.Solid.makeCylinder(.22,2.54,(29.95,-18,-.5),(0,1,0)))
c.Compound.makeCompound(kept).exportStep('../RevW/RevW-wire-link.step')
