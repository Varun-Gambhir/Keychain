import sexpdata as sp,sys,math
from sexpdata import loads,dumps as d, Symbol as S
from pathlib import Path as P
def ls(a,k):return [i for i in a if isinstance(i,list) and str(i[0])==k]
def g(a,k):return next(iter(ls(a,k)),[None,''])
def val(a,k):return g(a,k)[1]
import shapely as sh,numpy as np
from shapely.geometry import box,Polygon,LineString,Point
def copper(v):
 b=loads(P('../Rev'+v+'/Keychain.kicad_pcb').read_text())
 layers={'F.Cu':[], 'B.Cu':[]}; posts=[]; rf={l:[] for l in layers}
 def add(l,z,n=''):
  for k in layers:
   if l in [k,'*.Cu']:(rf if n in ['/ANT','/RF'] else layers)[k].append(z)
 for a in ls(b,'zone'):
  for p in ls(a,'filled_polygon'):
   add(val(p,'layer'),Polygon([q[1:]for q in ls(g(p,'pts'),'xy')]).buffer(0))
 for a in ls(b,'segment'):
  add(val(a,'layer'),LineString([g(a,'start')[1:],g(a,'end')[1:]]).buffer(val(a,'width')/2),val(a,'net'))
 for a in ls(b,'via'):
  xy=g(a,'at')[1:];posts.append(xy);add('*.Cu',Point(*xy).buffer(val(a,'size')/2),val(a,'net'))
 for a in ls(b,'footprint'):
  x,y,*k=g(a,'at')[1:];t=math.radians(k[0] if k else 0)
  for p in ls(a,'fp_rect'):
   if val(p,'layer')=='F.Cu':add('F.Cu',box(*(np.array(g(p,'start')[1:])+[x,y]),*(np.array(g(p,'end')[1:])+[x,y])),'/ANT')
  for p in ls(a,'pad'):
   u,w,*k=g(p,'at')[1:];X=x+u*math.cos(t)+w*math.sin(t);Y=y+w*math.cos(t)-u*math.sin(t)
   W,H=g(p,'size')[1:]
   if k and k[0]%180:W,H=H,W
   if str(p[2])=='np_thru_hole':continue
   z=Point(X,Y).buffer(W/2) if str(p[3])=='circle' else box(X-W/2,Y-H/2,X+W/2,Y+H/2)
   add(val(p,'layers'),z,val(p,'net'))
   if str(p[2])=='thru_hole':posts.append([X,Y])
 if v=='W':add('B.Cu',box(107.30,95.25,107.60,96.21),'/RF')
 for l in layers:
  a=sh.union_all(rf[l]);z=sh.union_all(layers[l]); print(l,len(layers[l]),a.bounds,z.area)
  yield l,z,a,posts
