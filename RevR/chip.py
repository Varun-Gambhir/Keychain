import cadquery as c
block=c.Solid.makeBox
s=block(3.98,3.98,.70,(-1.99,-1.99,.05)).cut(c.Solid.makeCylinder(.15,.05,(-1.47,1.47,.72)))
parts=[s,block(2.7,2.7,.05,(-1.35,-1.35,0))]
for a in range(4):
 for i in range(7):
  parts.append(block(.35,.2,.05,(-2,1.1-.4*i,0)).rotate((0,0,0),(0,0,1),90*a))
c.Compound.makeCompound(parts).exportStep('models/CH592F_QFN28_4x4_P0.4_EP2.7.step')
