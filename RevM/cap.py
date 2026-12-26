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
 Path(name+'.stl').write_bytes(b'Rev M mm'.ljust(80)+len(a).to_bytes(4,'little')+a.tobytes())
front=read('Hood_Front').translate((-4.251823,3.016431,-1))
back=read('Hood_Back').translate((0,3.016431,-10.199701))
cap=read('Button').rotate((0,90,0)).translate((21.35,5.05,-1))
q=cap+M.cube((2.35,1.6,1.0)).translate((19.18,4.25,-1.18))
q+=M.cube((2.6,3.6,.83)).translate((19.0,3.25,.28))
assert len(q.decompose())==1
for d in [0,.18,.38,.58,-.15,-.3,-.45]:
 print(d,[(q.translate((-d,0,0))^a).volume() for a in [front,back]])
stl(q.rotate((0,90,0)).translate((1,-5.05,26.8)),'Button-M-print')
stl(q.translate((17.7,-20.5,0)),'Button-M-STEP-position')
stl(front.translate((17.7,-20.5,0)),'Hood-Front-STEP-position')
stl(back.translate((17.7,-20.5,0)),'Hood-Back-STEP-position')

sw=M.cube([3.2,4,1.2]).translate((15.8,3.05,-1.285))
pcb=M.cube([36.8,41,1.11]).translate((-18.4,-20.5,0))
for d in [0,.18,.38,.58,.6,.61]:
 a=q.translate((-d,0,0))
 print('Travel',d,'PCB', (a^pcb).volume(),'SW envelope',(a^sw).volume())
assert (sw^front).volume()+(sw^back).volume()==0
assert (q^sw).volume()==0
assert (q.translate((-.58,0,0))^pcb).volume()==0
assert (q.translate((-.61,0,0))^pcb).volume()>0

