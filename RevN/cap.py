import manifold3d as m,numpy as np
from pathlib import Path
M=m.Manifold
dtype=[("n","3f"),("v","(3,3)f"),("a","u2")]
def read(name):
 a=np.fromfile('../Enclosure2/STL/'+name+'.stl',dtype=dtype,offset=84)['v'].reshape(-1,3)
 v,i=np.unique(a,axis=0,return_inverse=True)
 q=M(m.Mesh(v,i.reshape(-1,3).astype('uint32')))
 print(name,q.status(),q.volume())
 assert q.volume()>0
 return q
def stl(q,name):
 mesh=q.to_mesh()
 t=mesh.vert_properties[mesh.tri_verts,:3]
 a=np.zeros(len(t),dtype=dtype);a['v']=t
 n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);a['n']=n/np.linalg.norm(n,axis=1)[:,None]
 Path(name+'.stl').write_bytes(b'Rev N mm'.ljust(80)+len(a).to_bytes(4,'little')+a.tobytes())
front=read('Hood_Front').translate((-4.251823,3.016431,-1))
back=read('Hood_Back').translate((0,3.016431,-10.199701))
cap=read('Button').rotate((0,90,0)).translate((21.35,5.05,-1))
print(cap.bounding_box())
q=cap+M.cube((.6,2.5,2.5)).translate((21.03,3.8,-3.585))
q+=M.cube((3.15,3.6,.83)).translate((18.95,3.25,.28))
sw=M.cube((2.75,4.5,4.5)).translate((13.85,2.8,-4.585))+M.cylinder(4.25,1.2).rotate((0,90,0)).translate((16.6,5.05,-2.335))
for d in [0,.18,.38,.48,.55,-.3]:
 a=q.translate((-d,0,0))
 print(d,len(q.decompose()),[(a^b).volume() for b in [front,back,sw]],[(sw^b).volume() for b in [front,back]])
assert len(q.decompose())==1
for d in np.linspace(0,.55,56):
 a=q.translate((-d,0,0))
 assert all(abs((a^b).volume())<1e-6 for b in (front,back))
 if d<=.18: assert abs((a^sw).volume())<1e-6
stl(q.rotate((0,90,0)).translate((1,-5.05,26.8)),'Print/Button-N-print')
stl(q.translate((17.7,-20.5,0)),'Button-N-STEP-position')
for n,v in [('Front',front),('Back',back)]:stl(v.translate((17.7,-20.5,0)),'Hood-'+n+'-STEP-position')
