"""Reduced-order RF sweep. This is separate from the radiator-only FDTD problem."""
from pathlib import Path
import numpy as np, itertools, csv, sys
dataset=sys.argv[1] if len(sys.argv)>1 else 'board-hood-tuned-single-ultra'
frequency,s11,real,imag=np.loadtxt('../RevU/EM/'+dataset+'/s11.csv',delimiter=',').T
b=(frequency>=2402)&(frequency<=2480)
f=frequency[b]*1e6;s=2j*np.pi*f
za=real[b]+1j*imag[b]
def line(z,r,length,eps):
 t=np.tanh(s*length*.001*np.sqrt(eps)/299792458)
 return r*(z+r*t)/(r+z*t)
def reflect(z,z0):return 20*np.log10(abs((z-z0)/(z+z0)))
for v in 'UV':
 d={r['net']:float(r['total_mm']) for r in csv.DictReader(open(v+'-copper.csv'))}
 rows=[['Z0','eps_eff','transition_nH','L_nH','C_chip_pF','C_coax_pF','worst_dB','worst_MHz','mid_real','mid_imag']]
 for R,eps,via in itertools.product([47,50.5,54],[2.7,3.1,3.5],[.45,.9,1.35]):
  z=line(za,R,d['ANT']-.34,eps)+s*via*1e-9
  for l,c1,c2 in (itertools.product([2.1,2.4,2.7],[1.4,1.5,1.6],[1.4,1.5,1.6]) if v=='U' else [(0,0,0)]):
   t=1/(1/z+s*c2*1e-12)+s*l*1e-9
   Z=line(1/(1/t+s*c1*1e-12),R,d['RF'],eps)
   w=reflect(Z,35 if v=='U' else 50)
   rows.append([R,eps,via,l,c1,c2,max(w),f[w.argmax()]/1e6,Z[40].real,Z[40].imag])
   if (R,eps,via)==(50.5,3.1,.9) and l in (0,2.4) and c1==c2 and c1 in (0,1.5):
    print('typ',v,rows[-1]);np.savetxt(v+'-chip.csv',np.c_[f/1e6,w],header='MHz,reflection_dB',delimiter=',')
 with open(v+'-feed.csv','w') as file:csv.writer(file).writerows(rows)
 print(v,'range dB',np.percentile([a[6] for a in rows[1:]],[0,50,100]))
for fr in [2.442,4.8,7.2]:
 q=2j*np.pi*fr*1e9;y=q*1.5e-12;z=q*2.4e-9
 print('ideal CLC only S21',fr,20*np.log10(abs(2/(2*(1+y*z)+z/50+50*(2*y+z*y*y)))))
