from pathlib import Path
import numpy as np,sys,platform,os
assert platform.machine()=='arm64'
from openEMS import openEMS
from CSXCAD import ContinuousStructure
from gerbonara import GerberFile
case=sys.argv[1]
fine='fine' in case
out=Path(case).resolve()
out.mkdir(exist_ok=True)
fd=openEMS(NrTS=26000 if 'pilot' in case else 110000,EndCriteria=1e-5)
fd.SetGaussExcite(2.45e9,1.65e9)
fd.SetBoundaryCond(['MUR']*6)
cs=ContinuousStructure();fd.SetCSX(cs)
m=cs.GetGrid();m.SetDeltaUnit(.001)
def box(mat,p,q,r=10):mat.AddBox(p,q,priority=r)
metal=cs.AddMetal('Copper')
fr=cs.AddMaterial("FR4",epsilon=4.3,kappa=.02*2*np.pi*2.45e9*8.854e-12*4.3)
from geom import copper,sh
h=float(case[1:4])-.09
box(fr,[-.7,0,-h],[36.1,41,0],1)
pitch=.16 if fine else .2
X=np.arange(-.25,36,pitch) if not fine else np.arange(-.05,36,pitch)
Y=np.arange(.15,41,pitch) if not fine else np.arange(.15,41,pitch)
# center the port and align the antenna feed
X+=8.15-X[np.argmin(abs(X-8.15))]
Y+=23.00-Y[np.argmin(abs(Y-23.00))]
for l,z,a,posts in copper(case[0]):
 level=0 if l=='F.Cu' else -h
 xx,yy=np.meshgrid(X+99.3,Y+70)
 sh.prepare(a);sh.prepare(z)
 A=sh.contains_xy(a,xx,yy);G=sh.contains_xy(z,xx,yy)
 from scipy.ndimage import binary_dilation,label
 G &= ~binary_dilation(A,structure=np.ones((3,3))) | ((yy>104.6)&(xx<(106.92 if case[0]=='W' else 106.72)))
 M=A|G
 print('RF islands',label(A)[1], 'port', M[np.argmin(abs(Y-23.00)),np.argmin(abs(X-8.15))-3:np.argmin(abs(X-8.15))+6])
 for transpose in (False,True):
  for y,row in zip(X if transpose else Y,M.T if transpose else M):
   axis=Y if transpose else X
   for i,j in np.flatnonzero(np.diff(np.r_[False,row,False])).reshape(-1,2):
    if j-i<2:continue
    def node(x):return [y,x,level] if transpose else [x,y,level]
    box(metal,node(axis[i]),node(axis[j-1]))
for x,y in posts:
 x=X[np.argmin(abs(X-x+99.3))];y=Y[np.argmin(abs(Y-y+70))]
 box(metal,[x,y,-h],[x,y,0])
print(len(posts))
box(metal,[24.83,35.2,-h-3.345],[33.77,42,-h])
box(metal,[6.5,2.5,-h-7.755],[26.5,32.5,-h-2.755])
box(metal,[0,.75,2.1],[35.4,34.25,2.1])
box(metal,[31.55,13.2,-h-4.58],[38.55,17.7,-h])
if 'hood' in case:
 import json
 polymer=cs.AddMaterial('Hood',epsilon=2.8,kappa=.018*2*np.pi*2.45e9*8.854e-12*2.8)
 for yy,z1,z2 in json.loads(Path('profile.json').read_text()):
  box(polymer,[1.85,yy,z1],[23.35,yy+.5,z2],2)
 m.AddLine('y',[41.5,42,42.5,43,43.5])
 m.AddLine('z',[-11.4,-9.6,-6,-2.2,1,3.3,4,5,6,6.8])
if case[0]=='U':
 def node(x,y):
  i=np.argmin(abs(X-x));j=np.argmin(abs(Y-y))
  assert M[j,i],(x,y)
  return [X[i],Y[j],-h]
 for name,y in [('C13',24.60),('C14',27.16)]:
  box(cs.AddLumpedElement(name,C=1.5e-12,ny='x',caps=True),node(6.95,y),node(7.75,y),18)
 box(cs.AddLumpedElement('L2',L=2.4e-9,ny='y',caps=True),node(8.15,26.10),node(8.15,25.30),18)
port=fd.AddLumpedPort(1,50,[8.15,23.00-round(.4/pitch)*pitch,-h],[8.15,23.00,-h],'y',1.0,priority=20)
m.AddLine('x',[-40,*X,76]);m.AddLine('y',[-40,*Y,81])
m.AddLine('z',[-41,-h-7.755,-h-3.345,-h-2.755,*np.linspace(-h,0,6),2.1,42])
m.SmoothMeshLines('all',4.6,1.45)
for d in 'xyz':
 a=m.GetLines(d);print(d,len(a),min(np.diff(a)),flush=True)
cs.Write2XML(str(out/'model.xml'))
if 'post' not in sys.argv:fd.Run(str(out),numThreads=1 if "single" in case else 4,cleanup=False)
f=np.arange(1000,3901)*1e6
port.CalcPort(str(out),f)
s=port.uf_ref/port.uf_inc
z=port.uf_tot/port.if_tot
db=20*np.log10(abs(s))
np.savetxt(out/'s11.csv',np.c_[f/1e6,db,z.real,z.imag],delimiter=',',header='MHz,S11_dB,R_ohm,X_ohm')
for i in [np.argmin(db),1400,1442,1484]:print(f[i]/1e6,db[i],z[i])

