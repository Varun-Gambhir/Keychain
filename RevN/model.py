import cadquery as c
def box(x,y,z,a,b,h):
 return c.Solid.makeBox(a,b,h,(x,y,z))
s=box(0,-2.25,0,2.75,4.5,4.5).fuse(c.Solid.makeCylinder(1.2,4.25,(2.75,0,2.25),(1,0,0)))
for x,y in [(.775,-1.5),(.775,1.5),(2.625,0)]:
 s=s.fuse(box(x-.125,y-.35,-2,.25,.7,2))
s.exportStep('models/TSC017A07026A.step')
b=c.importers.importStep("models/Insulator-J.step").val()
b.cut(box(-2,11.75,-1,6,2.75,2)).exportStep('models/Insulator-N.step')
