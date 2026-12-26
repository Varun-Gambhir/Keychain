from pathlib import Path
import numpy as np,matplotlib.pyplot as plt,csv
cases=['W1.0hood','W1.2hood','W1.6hood','W1.2hoodfine','U1.0hood','U1.2hood','U1.6hood']
fig,(ax,bx)=plt.subplots(2,1,figsize=(10,7),sharex=True,layout='constrained')
rows=[['Board','mm','grid mm','reference ohm','local dip MHz','dip dB','2402 dB','2440 dB','2480 dB','worst BLE dB','worst MHz','R at 2440','X at 2440']]
for case,color in zip(cases,['#168878','#1856ac','#c15b1d','#7139bc','#168878','#1856ac','#c15b1d']):
 p=Path(case)
 if not (p/'s11.csv').exists():continue
 f,d,r,x=np.loadtxt(p/'s11.csv',delimiter=',').T
 z=r+1j*x
 ble=(f>=2402)&(f<=2480)
 local=(f>=2200)&(f<=2700)
 for ref in ([50,35] if case.startswith('U') else [50]):
  y=20*np.log10(abs((z-ref)/(z+ref)))
  grid=.16 if 'fine' in case else .2
  line='--' if grid==.16  else '-'
  if ref==50 and case[0]=='U':continue
  label=f'{case[1:4]} mm · {grid:.2f} mm mesh' if case[0]=='W' else f'{case[1:4]} mm · {ref} Ω reference'
  (ax if case[0]=='W' else bx).plot(f,y,line,color=color,label=label,lw=2)
  rows.append([case[0],case[1:4],grid,ref,*np.round([f[local][y[local].argmin()],min(y[local]),*np.interp([2402,2440,2480],f,y),max(y[ble]),f[ble][y[ble].argmax()],r[1440],x[1440]],2)])
for a,title in [(ax,'Rev W    CH592F   /   50 Ω reference'),(bx,'Rev U    ESP32-H2   /   35 Ω target')]:
 a.set_xlim(2200,2700);a.set_ylim(-32,1);a.set_ylabel('Reflection (dB)');a.grid(alpha=.17);a.axvspan(2402,2480,color='#26ba85',alpha=.13);a.axhline(-10,color='grey',ls=':',lw=1)
 a.set_title(title,loc='left',weight='bold');a.legend(fontsize=9,ncol=2,loc='lower right')
bx.set_xlabel('Frequency (MHz)    •    Green shading covers BLE channel centers')
fig.savefig('comparison.png',dpi=175)
with open('comparison.csv','w') as q:csv.writer(q).writerows(rows)
