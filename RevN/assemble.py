import cadquery as c
def slot(x,l,w,d):
 return c.Workplane('YZ',origin=(x,5.05,-1)).slot2D(l,w).extrude(d)
cap=slot(21.35,9.6,6,1.2).union(slot(22.55,8,4.4,4.25).edges('>X').fillet(1))
for v in [c.Solid.makeBox(.6,2.5,2.5,(21.03,3.8,-3.585)),c.Solid.makeBox(3.15,3.6,.83,(18.95,3.25,.28))]:cap=cap.union(v)
q=cap.val().translate((17.7,-20.5,0))
q.exportStep('Button-N.step')
a=c.importers.importStep('Keychain-assembly.step').val()
ss=a.Solids()
for i in [13,22,40]:
 for j,t in enumerate(ss):
  if i!=j and j!=96: assert ss[i].intersect(t).Volume()<1e-5,(i,j)
for d in [0,.18,.38,.48,.55]:
 p=q.translate((-d,0,0))
 for j,t in enumerate(ss):
  if j==40 and d>.18:t=t.translate((.18-d,0,0))
  assert p.intersect(t).Volume()<1e-5,(d,j)
print('Switch to shunt, OLED, switch to cap, plate to shunt',ss[40].distance(ss[22]),ss[40].distance(ss[8]),ss[40].distance(q),ss[13].distance(ss[22]))
c.Compound.makeCompound([a,q]).exportStep('RevN-with-button.step')
