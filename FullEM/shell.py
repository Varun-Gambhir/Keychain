"""Compare assembled STEP solids with aligned hood STL volumes at rest."""
import numpy as np, trimesh as tr, cadquery as cq, manifold3d as mf
from pathlib import Path
def manifold(m):
 return mf.Manifold(mf.Mesh(vert_properties=np.array(m.vertices,dtype=np.float32),tri_verts=np.array(m.faces,dtype=np.uint32)))
for v in 'WU':
 p=Path('../Rev'+v)
 shells={f.name:manifold(tr.load(f)) for f in p.glob('Hood*.stl')}
 for k,b in shells.items():print(k,b.status(),b.volume(),flush=True)
 solids=cq.importers.importStep(str(p/('Rev'+v+'-with-button.step')) if v=='W' else 'RevU-APL502030.step').val().Solids()
 print(v,len(solids),flush=True)
 for i,s in enumerate(solids):
  pts,tri=s.tessellate(.015,.12)
  mesh=tr.Trimesh(vertices=[x.toTuple() for x in pts],faces=tri,process=True)
  t=manifold(mesh)
  if t.is_empty():print('skipped',i,t.status(),mesh.bounds.tolist());continue
  for k,b in shells.items():
   a=t^b
   if a.volume()>1e-5:print(k,i,round(a.volume(),6),a.bounding_box(),flush=True)
