import sys, numpy as np
from pathlib import Path
from openEMS import openEMS
from CSXCAD import ContinuousStructure
kind=sys.argv[1]; val=float(sys.argv[2]); geom=sys.argv[3]; letype=int(sys.argv[4]); out=Path(sys.argv[5]).resolve(); out.mkdir(exist_ok=True)
fd=openEMS(NrTS=30000,EndCriteria=-60)
fd.SetGaussExcite(2.45e9,1.65e9)
fd.SetBoundaryCond(['MUR']*6)
cs=ContinuousStructure(); fd.SetCSX(cs)
m=cs.GetGrid(); m.SetDeltaUnit(.001)
m.AddLine('x',np.arange(0,5.01,.1)); m.AddLine('y',np.arange(0,4.01,.1)); m.AddLine('z',np.arange(-1,1.01,.1))
metal=cs.AddMetal('Copper')
def box(mat,p,q,pr=10): mat.AddBox(p,q,priority=pr)
# two coplanar pads at z=0, gap x=2.0..2.2
box(metal,[0.5,0.5,0],[2.0,3.5,0])
box(metal,[2.2,0.5,0],[3.7,3.5,0])
port=fd.AddLumpedPort(1,50,[2.0,1.0,0],[2.2,1.0,0],'x',1.0,priority=20)
le=None
if kind=='C':
    le=cs.AddLumpedElement('LE',C=val*1e-12,ny='x',caps=True,LEtype=letype)
elif kind=='L':
    le=cs.AddLumpedElement('LE',L=val*1e-9,ny='x',caps=True,LEtype=letype)
elif kind=='R':
    le=cs.AddLumpedElement('LE',R=val,ny='x',caps=True,LEtype=letype)
elif kind=='none':
    le=None
if le is not None:
    if geom=='line':
        box(le,[2.0,2.0,0],[2.2,2.0,0],18)
    elif geom=='sheet':
        box(le,[2.0,0.5,0],[2.2,3.5,0],18)
    elif geom=='halfgap':
        box(le,[2.0,0.5,0],[2.1,3.5,0],18)
    elif geom=='twoGap':
        box(le,[2.0,0.5,0],[2.2,3.5,0],18)
fd.Run(str(out),numThreads=1,cleanup=False)
f=np.arange(1800,2801)*1e6
port.CalcPort(str(out),f)
z=port.uf_tot/port.if_tot
w=2*np.pi*f
outv=[]
for ff in [1800.,2200.,2440.,2800.]:
 i=int(np.argmin(abs(f-ff*1e6)))
 outv.append(f'{ff:.0f}MHz:Z={z[i].real:.3f}{z[i].imag:+.3f}j Ceff={(-1/(w[i]*z[i].imag)*1e12) if z[i].imag<0 else 0:.3f}pF Leff={z[i].imag/w[i]*1e9:.3f}nH')
print(f'{kind} {val} {geom} LEtype={letype} | '+' | '.join(outv),flush=True)
