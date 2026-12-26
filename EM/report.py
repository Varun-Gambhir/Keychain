import numpy as np, matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
fig,ax=plt.subplots(figsize=(10.5,5.8))
ax.axvspan(2402,2480,color='#e4f5ed')
ax.axhline(-10,ls=':',color='#61718a')
out=['variant,mesh,resonance_MHz,min_S11_dB,worst_BLE_dB,S11_2402,S11_2440,S11_2480']
for variant,n,color in [('','Original','#476391'),('-long','+0.35 mm','#c06925'),('-mid','+0.19 mm selected','#087b68')]:
 for mesh in ['dense','ultra']:
  x,y,*_=np.loadtxt(f'final{variant}-{mesh}/s11.csv',delimiter=',').T
  band=(x>=2402)&(x<=2480)
  ind=np.argmin(np.where((x>=2250)&(x<2650),y,0))
  out.append(','.join([n,mesh]+[f'{v:.2f}' for v in (x[ind],y[ind],max(y[band]),*np.interp([2402,2440,2480],x,y))]))
  if mesh=='ultra' or variant=='-mid':ax.plot(x,y,c=color,lw=2.5 if mesh=='ultra' else 1.4,ls='-' if mesh=='ultra' else '--',label=n+(' (0.16 mm mesh)' if mesh=='dense' else ''))
ax.set(xlim=(2330,2550),ylim=(-41,0),xlabel='Frequency (MHz)',ylabel='S11 (dB)')
ax.text(2441,-3,'BLE channels',ha='center',color='#015847')
ax.grid(alpha=.19);ax.legend(loc='lower right',fontsize=9)
ax.set_title('Rev R   /   Simulated antenna input match',loc='left',pad=12,fontweight='bold',fontsize=16)
fig.text(.08,.02,'openEMS  •  50 Ω feed at antenna  •  Solid curves use 0.12 mm local mesh  •  Approximate metal and ground geometry',fontsize=10)
fig.tight_layout(rect=[0,.06,1,1]);fig.savefig('RevR-S11.png',dpi=170)
Path('summary.csv').write_text('\n'.join(out)+'\n')
print(*out,sep='\n')
