from pathlib import Path
import numpy as np,matplotlib.pyplot as plt,csv
fig,axes=plt.subplots(2,1,figsize=(9,7),layout='constrained',sharex=True)
rows=[['Board','revision','grid mm','reference ohm','dip MHz in 2200 to 2700','dip dB','2402 dB','2440 dB','2480 dB','worst BLE dB','worst MHz','R at 2440','X at 2440']]
for ax,v,ref in zip(axes,'WU',[50,35]):
 for base,step,c,style in [('previous',.2,'#898b97','--'),('new',.2,'#136eac','-'),('new',.16,'#c15114','-')]:
  folder=v+'1.2hood'+('fine' if step==.16 else '')
  p=Path('baseline' if base=='previous' else '.')/folder/'s11.csv'
  if not p.exists():continue
  f,_,r,x=np.loadtxt(p,delimiter=',').T
  z=r+1j*x;y=20*np.log10(abs((z-ref)/(z+ref)))
  ble=(f>=2402)&(f<=2480);band=(f>=2200)&(f<=2700)
  ax.plot(f,y,style,color=c,lw=2,label=f'{base.title()}  ·  {step:.2f} mm')
  rows.append([v,base,step,ref,*np.round([f[band][y[band].argmin()],min(y[band]),*np.interp([2402,2440,2480],f,y),max(y[ble]),f[ble][y[ble].argmax()],r[1440],x[1440]],2)])
 ax.set_xlim(2200,2700);ax.set_ylim(-36,1);ax.set_ylabel('Reflection (dB)');ax.grid(alpha=.17);ax.axvspan(2402,2480,color='#26ba85',alpha=.13);ax.axhline(-10,color='grey',ls=':',lw=1)
 ax.set_title(f'Rev {v}   /   {ref} Ω reference',loc='left',weight='bold');ax.legend(loc='lower left',ncol=3,fontsize=9)
axes[-1].set_xlabel('Frequency (MHz)   •   Shaded range covers BLE channel centers')
fig.savefig('Comparison.png',dpi=155)
with open('Comparison.csv','w') as q:csv.writer(q).writerows(rows)
