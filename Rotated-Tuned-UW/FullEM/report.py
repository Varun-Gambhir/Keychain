from pathlib import Path
import numpy as np,csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
fig,axs=plt.subplots(2,1,figsize=(10,7),layout='constrained')
rows=[['rev','case','reference_ohm','dip_MHz_2000_2799','dip_dB','2402_dB','2440_dB','2480_dB','worst_dB','worst_MHz','points_at_or_below_minus10_of_79','R2440','X2440']]
for ax,v,ref in zip(axs,'UW',[35,50]):
 paths=[Path(f'base{v}.csv')]+sorted(Path('.').glob(f'{v}*/s11.csv'))
 for p in paths:
  f,s,r,x=np.loadtxt(p,delimiter=',').T
  assert np.array_equal(f,np.arange(1000,3901)) and np.isfinite(r+x).all()
  z=r+1j*x
  d=20*np.log10(abs((z-ref)/(z+ref)))
  band=d[1402:1481];dip=1000+np.argmin(d[1000:1800])
  case=p.parent.name or 'baseline'
  rows.append([v,case,ref,f[dip],*np.round([d[dip],d[1402],d[1440],d[1480],max(band)],3),2402+np.argmax(band),sum(band<=-10),round(r[1440],3),round(x[1440],3)])
  if case not in ('baseline',v+'1.2hood',v+'1.2hoodfine'):continue
  title,color,ls=('Previous rotated','#78879c','--') if case=='baseline' else ('Tuned 0.16 mm mesh','#3068b3','-') if 'fine' in case else ('Tuned 0.20 mm mesh','#008366','-')
  ax.plot(f,d,label=f'{title}    {max(band):.2f} dB worst',color=color,lw=2,ls=ls)
 ax.axhline(-10,ls=':',color='#ba5014')
 ax.axvspan(2402,2480,color='#51b694',alpha=.13)
 ax.set_xlim(2100,2700);ax.set_ylim(-32,0);ax.set_ylabel('Reflection (dB)');ax.grid(alpha=.15)
 ax.set_title(f'Rev {v}   /   {ref} Ω reference',loc='left',weight='bold');ax.legend(loc='lower left',fontsize=9)
axs[-1].set_xlabel('Frequency (MHz)')
fig.suptitle('Rotated MCU    ·    Antenna tuning    ·    BLE band shaded',fontsize=16)
fig.savefig('comparison.png',dpi=160)
with open('comparison.csv','w') as f:csv.writer(f).writerows(rows)
