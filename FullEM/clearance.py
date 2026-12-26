import cadquery as c
from pathlib import Path
import trimesh as tr,numpy as np
for v in 'WU':
 p=Path('../Rev'+v)
 a=c.importers.importStep(str(p/'Keychain-assembly.step')).val().Solids()
 for name,z,w,l,h in [('cell',-5.255,20,30,5),('plate',-2.505,20.5,30.5,.30)]:
  q=c.Workplane('XY').box(w,l,h).val().translate((16.5,-17.5,z))
  candidates=[]
  for j,t in enumerate(a):
   b=t.BoundingBox()
   if v=="U" and j in (15,16,17):continue
   if b.zmin>-.01 or b.zmin<-2.3 and 12<b.xlen<31:continue
   candidates.append((q.distance(t),j))
  print(v,name,sorted(candidates)[:3])
  if v=='U':continue
  for f in p.glob('Hood*.stl'):
   m=tr.load(f)
   import manifold3d as mf
   shell=mf.Manifold(mf.Mesh(vert_properties=np.array(m.vertices,dtype=np.float32),tri_verts=np.array(m.faces,dtype=np.uint32)))
   b=mf.Manifold.cube((w,l,h),True).translate((16.5,-17.5,z))
   print(f.name,shell.min_gap(b,5))
