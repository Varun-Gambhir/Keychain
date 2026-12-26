import numpy as np,trimesh,json
from pathlib import Path
a=[]
for p in sorted(Path('../RevU').glob('Hood*stl')):
 m=trimesh.load(p)
 for y in np.arange(30.25,43.5,.5):
  points,idx,_=m.ray.intersects_location([[26,-y,-20]],[[0,0,1]])
  z=sorted(points[:,2]-1.2)
  if len(z)==2:a.append([float(y-.25),*[float(round(i,2))for i in z]])
Path('../RevU/EM/profile.json').write_text(json.dumps(a))
