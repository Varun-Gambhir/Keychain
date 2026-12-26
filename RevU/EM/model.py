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
fd=openEMS(NrTS=180000,EndCriteria=1e-4)
fd.SetGaussExcite(2.45e9,1.65e9)
fd.SetBoundaryCond(['MUR']*6)
cs=ContinuousStructure();fd.SetCSX(cs)
m=cs.GetGrid();m.SetDeltaUnit(.001)
def box(mat,p,q,r=10):mat.AddBox(p,q,priority=r)
metal=cs.AddMetal('Copper')
fr=cs.AddMaterial('FR4',epsilon=4.0 if 'lowDk' in case else 4.6 if 'highDk' in case else 4.3,kappa=.02*2*np.pi*2.45e9*8.854e-12*4.3)
box(fr,[-.7,0,-1.11],[36.1,41,0],1)
# Effective board ground, stepped at actual antenna boundary.
for z in [-1.11,0]:
 box(metal,[-.2,.5,z],[16.6,40.5,z])
 if z<0:box(metal,[16.6,.5,z],[35.6,35.41,z])
 else:
  box(metal,[16.6,.5,z],[35.6,33.5,z])
  box(metal,[16.6,33.5,z],[19.52,35.41,z])
  box(metal,[20.38,33.5,z],[35.6,35.41,z])
vias=[(17.85,35.41),(18.85,34.9),(20.95,34.9),(22.4,34.55),(24.9,34.55),(28,34.55),(30.5,34.55),(16,28),(6.25,32),(10,15),(19.95,15),(30,15),(3,3),(33,3),(3,28),(33,28)]
for x,y in vias:
 box(cs.AddMetal(f"via{x}_{y}"),[x,y,-1.11],[x,y,0])
g=GerberFile.open('input/Keychain-F_Cu.gtl' if 'board' in case else 'antenna.gtl')
rects=[]
for o in g.objects:
 for p in o.to_primitives():
  (x,v),(u,y)=p.bounding_box()
  if type(p).__name__=='ArcPoly' and y<=-105.09 and x>=116.69 and u<=131.55 and v>=-110.01:
   rects.append(tuple(round(t,4) for t in (x-99.3,-y-70,u-99.3,-v-70)))
assert len(rects)==12,rects
tip=float(sys.argv[2]); shift=float(sys.argv[3])
def adjust(x,y,u,v):
 if "mid" in case:
  if x==31.3:x+=.19;u+=.19
  elif u==31.3:u+=.19
 if "long" in case:
  if x==31.3:x+=.35;u+=.35
  elif u==31.3:u+=.35
 if x==31.49: y+=tip
 if x==17.4:
  x+=shift
  if u==18.3:u+=shift
 return tuple(round(i,4) for i in (x,y,u,v))
rects=[adjust(*r) for r in rects]
print(rects)
for x,y,u,v in rects: box(cs.AddMetal(f"ae{x}_{y}_{u}"),[x,y,0],[u,v,0])
box(metal,[19.67,34.55,0],[20.23,35.41,0])
if 'bare' not in case:
 shield=cs.AddMetal('NearbyMetal')
 box(shield,[6.23,35.2,-4.455],[15.17,42,-1.11])
 box(shield,[6.5,5.75,-8.86],[26.5,25.75,-3.865])
 box(shield,[0,.75,2.1],[35.4,34.25,2.1])
if 'case' in case:
 polymer=cs.AddMaterial('CaseApprox',epsilon=2.8,kappa=.018*2*np.pi*2.45e9*8.854e-12*2.8)
 box(polymer,[-1.5,41.4,-9],[36.9,42.9,4],2)
 box(polymer,[15.8,35.5,1.6],[36.9,41.4,3.1],2)
 m.AddLine('y',[41.4,42.9]);m.AddLine('z',[1.6,3.1])
if 'hood' in case:
 import json
 polymer=cs.AddMaterial('Hood',epsilon=2.8,kappa=.018*2*np.pi*2.45e9*8.854e-12*2.8)
 for yy,z1,z2 in json.loads(Path('profile.json').read_text()):
  box(polymer,[16,yy,z1],[35.7,yy+.5,z2],2)
 m.AddLine('y',[41.5,42,42.5,43,43.5])
 m.AddLine('z',[-11.4,-9.6,-6,-2.2,1,3.3,4,5,6,6.8])
port=fd.AddLumpedPort(1,50,[19.95,34.55,-1.11],[19.95,34.55,0],'z',1.0,priority=20)
X=[-40,-.7,3,6.25,10,15.15,16.6,17.4,17.85,18.3,18.85,19.52,19.95,20.38,20.95,32.5,35.6,36.1,76]
Y=[-40,0,3,6,10,15,20,24,28,31,33.5,34.25,34.55,34.9,35.41,35.56,41,81]
X.extend([-.2,6.5,26.6]);Y.extend([.5])
for x,y in vias:
 if min(abs(x-a) for a in X)>.14:X.append(x)
 if min(abs(y-a) for a in Y)>.14:Y.append(y)
for x,y,u,v in rects:X.extend([x,u]);Y.extend([y,v])
Y=[v for v in Y if v!=35.56 or tip==0 and not case.startswith('final')]
if shift:
 X=[v for v in X if v not in (17.4,18.3)]
 X.extend([17.4+shift,18.3+shift])
def lines(a,step,lo,hi):
 a=sorted(set(a));b=[a[0]]
 for x,y in zip(a,a[1:]):
  n=int(np.ceil((y-x)/step-1e-6)) if lo<=x<hi else 1
  b.extend(np.linspace(x,y,n+1)[1:])
 return b
m.AddLine('x',lines(X,.12 if 'ultra' in case else .16 if 'dense' in case else .25 if fine else .45,17.4,32.5))
m.AddLine('y',lines(Y,.12 if 'ultra' in case else .16 if 'dense' in case else .25 if fine else .45,34.25,41))
m.AddLine('z',[-41,-8.86,-4.5,-3.865,*np.linspace(-1.11,0,10 if 'ultra' in case else 8 if 'dense' in case else 6 if fine else 4),2.1,42])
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

