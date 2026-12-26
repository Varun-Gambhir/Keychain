import cadquery as c
a=c.importers.importStep('Keychain-assembly.step').val()
def bounds(s):
 b=s.BoundingBox()
 return [round(k,4) for k in (b.xmin,b.ymin,b.zmin,b.xmax,b.ymax,b.zmax)]
for i,s in enumerate(a.Solids()):
 x,y,z,X,Y,Z=bounds(s)
 if Z-z>4 or i==13: print(i,bounds(s))
for i in [13,22,40]:
 s=a.Solids()[i]
 for j,t in enumerate(a.Solids()):
  if j!=i and s.BoundingBox().enlarge(.001).isInside(t.BoundingBox()) if False else j!=i:
   if j==96: continue
   v=s.intersect(t).Volume()
   if v>1e-5: print(i,j,round(v,4),bounds(t))
b=c.importers.importStep("models/Insulator-J.step").val()
print(bounds(b))
