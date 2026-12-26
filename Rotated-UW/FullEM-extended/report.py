from pathlib import Path
import numpy as np, csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
fig,axes=plt.subplots(2,1,figsize=(10,7),layout='constrained')
rows=[['Rev','layout','reference_ohms','dip_MHz_2200_to_2700','dip_dB','2402_dB','2440_dB','2480_dB','worst_BLE_dB','worst_MHz','R2440','X2440','MHz_samples_at_or_below_minus10_of_79']]
for ax,(v,ref,chip) in zip(axes,[('U',35,'ESP32-H2'),('W',50,'CH592F')]):
 for layout,path in [('Original',f'original/{v}'),('Straight',f'original/{v}'),('Rotated',f'{v}1.2hood')]:
  f,raw,r,x=np.loadtxt(path+('/straight.csv' if layout=='Straight' else '/s11.csv'),delimiter=',').T
  assert np.isfinite(raw).all() and np.array_equal(f,np.arange(1000,3901))
  z=r+1j*x
  y=20*np.log10(abs((z-ref)/(z+ref)))
  if ref==50: assert np.max(abs(y-raw))<1e-5
  ble=(f>=2402)&(f<=2480)
  view=(f>=2200)&(f<=2700)
  lo=np.argmin(y[view]); hi=np.argmax(y[ble])
  rows.append([v,layout,ref,*np.round([f[view][lo],min(y[view]),*np.interp([2402,2440,2480],f,y),max(y[ble]),f[ble][hi],r[1440],x[1440]],2),sum(y[ble]<=-10)])
  ax.plot(f[view],y[view],label=f'{layout}   {max(y[ble]):.2f} dB worst in band',color='#718097' if layout=='Original' else '#b67927' if layout=='Straight' else '#007a70',lw=2)
 ax.axvspan(2402,2480,color='#69cdba',alpha=.16)
 ax.axhline(-10,color='#b25612',ls='--',lw=1)
 ax.set_xlim(2200,2700);ax.set_ylim(top=0);ax.grid(alpha=.13)
 ax.set_ylabel('Reflection (dB)')
 ax.set_title(f'Rev {v}    {chip}    /    {ref} Ω reference',loc='left',weight='bold')
 ax.legend(loc='lower right',fontsize=9)
axes[1].set_xlabel('Frequency (MHz)')
fig.suptitle('Rotated vs earlier layouts    ·    1.2 mm PCB    ·    BLE band shaded',fontsize=15)
fig.savefig('comparison.png',dpi=160)
with open('comparison.csv','w') as h:csv.writer(h).writerows(rows)
