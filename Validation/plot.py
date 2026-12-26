from pathlib import Path as P
import numpy as np,matplotlib,csv
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
ink='#142e45';blue='#007b86';orange='#b44412';faint='#658093'
plt.rcParams.update({'font.size':10,'text.color':ink,'xtick.color':ink,'ytick.color':ink,'axes.labelcolor':ink,'axes.titleweight':'bold','axes.titlepad':13,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False})
def prep(ax):
 ax.grid(axis='y',color='#d8e1e6',lw=.7);ax.tick_params(length=0,pad=6);ax.set_axisbelow(True)
def em(n):
 f,d,*_=np.loadtxt('../RevU/EM/'+n+'/s11.csv',delimiter=',').T
 return f,d
def worst(f,d):
 b=(f>=2402)&(f<=2480);return max(d[b])
root='board-hood-tuned-single-'
cases=[('Original in shell','board-hood-dense'),('0.80 mm trim','board-hood-single-ultra'),('Final dense',root+'dense'),('Final ultra',root+'ultra'),('Dk 4.0',root+'lowDk-fine'),('Dk 4.6',root+'highDk-fine')]
with open('em-summary.csv','w') as fp:
 w=csv.writer(fp);w.writerow(['Case','Resonance MHz','Worst dB 2402-2480','Peak depth dB'])
 for name,n in cases:
  f,d=em(n);w.writerow([name,f[d.argmin()],round(worst(f,d),3),round(min(d),3)])
fig,axes=plt.subplots(2,2,figsize=(13,8.6))
fig.subplots_adjust(top=.83,left=.08,bottom=.13,right=.97,wspace=.23,hspace=.54)
fig.text(.067,.94,'Keychain    /    RF validation',weight='bold',size=22)
fig.text(.067,.896,'REV U    ESP32-H2FH4S       •       REV V    CH592F       •       2.402–2.480 GHz       •       Simulated, pending bench verification',size=11,color=faint)
for i,ax in enumerate(axes.flat):
 prep(ax);ax.axhline(-10,color='#9b6844',ls='--',lw=1);ax.axvspan(2402,2480,color='#dff2ef');ax.set_ylim(-52,1);ax.set_xlabel('Frequency (MHz)');ax.set_ylabel('Reflection (dB)')
 if i!=3:
  ax.set_xlim(2250 if i==0 else 2320,2550)
  for j,k in enumerate([[0,3],[4,3,5],[2,3]][i]):
   name,n=cases[k];f,d=em(n)
   ax.plot(f,d,color=blue if k==3 else [orange,faint,ink][j],lw=2 if k==3 else 1.4,label=f'{name}   {f[d.argmin()]:.0f} MHz')
 else:
  ax.set_xlim(2402,2480);ax.set_ylim(-30,0)
  for v,col in [('U',orange),('V',blue)]:
   f,d=np.loadtxt(v+'-chip.csv',delimiter=',').T
   ax.plot(f,d,color=col,lw=2,label=f'Rev {v}   worst {max(d):.1f} dB')
 ax.legend(fontsize=8,loc='lower left',framealpha=.95)
 ax.set_title(['01    Antenna trim in modeled shell','02    FR-4 dielectric sensitivity','03    Mesh sensitivity','04    Feed and matching estimate'][i],loc='left')
fig.text(.067,.036,'Shading marks BLE channels. Dashed lines show the −10 dB design target. Panels 1–3 use a 50 Ω port. Panel 4 uses 35 Ω for U and 50 Ω for V.',fontsize=9)
fig.savefig('RF.png',dpi=155)
fig,axes=plt.subplots(2,2,figsize=(13,8.6))
fig.subplots_adjust(top=.83,left=.08,bottom=.13,right=.97,wspace=.23,hspace=.54)
fig.text(.067,.94,'Keychain    /    Electrical margins',weight='bold',size=22)
fig.text(.067,.896,'NGSPICE 47      •      588 transient cases      •      Purchased components only      •      Driver and load assumptions require measurements',size=11,color=faint)
for i,ax in enumerate(axes.flat):
 prep(ax)
 ax.set_title(['01    OLED rise time, 10 kΩ pull-ups','02    UART peak by edge time','03    Supply stress sweep','04    Regulated rail copper drop'][i],loc='left')
for v,col in [('U',orange),('V',blue)]:
 def rows(s):return list(csv.DictReader(open(v+'-'+s+'.csv')))
 ax=axes[0,0];d=rows('i2c')
 x=[15,35,65,100,150]
 y=[max(float(a['tr'])*1e9 for a in d if int(a['effective_pull_ohm'])==10000 and int(a['external_load_pF'])==c) for c in x]
 ax.plot(x,y,'o-' if v=='U' else 'x--',label='Rev '+v,color=col)
 ax.set(xlabel='External capacitance (pF)',ylabel='30–70% rise time (ns)')
 ax=axes[0,1];d=rows('uart');x=[.5,2,6]
 y=[max(float(a['vmax']) for a in d if float(a['edge_ns'])==c) for c in x]
 ax.plot(x,y,'o-',color=col,label='Rev '+v);ax.set(xlabel='Driver edge (ns)',ylabel='Unclamped peak (V)',xticks=x)
 ax=axes[1,0];d=rows('rail');x=[50,120,250,350]
 y=[min(float(a['vmin']) for a in d if round(float(a['load_A'])*1000)==c) for c in x]
 ax.plot(x,y,'o-',color=col,label='Rev '+v);ax.set(xlabel='Load (mA)',ylabel='Lowest voltage (V)',xticks=x)
 ax=axes[1,1]
 import re
 vals=[float(t) for t in re.findall(r"U4\.\d+': np.float64\(([\d.]+)",next(k for k in open('drop.txt') if k.startswith(v)))]
 ax.bar(['Rev '+v],[max(vals)],color=col,width=.42);ax.text(0 if v=='U' else 1,max(vals)+1,f'{max(vals):.1f} mV',ha='center');ax.set(ylabel='Maximum drop (mV)',ylim=(0,44))
for y,t in [(1000,'100 kHz'),(300,'400 kHz')]:axes[0,0].axhline(y,color=faint,ls=':',label=t)
axes[0,1].axhline(3.6,color=faint,ls=':',label='3.6 V screen')
axes[1,0].axhline(3.0,color=faint,ls=':',label='3 V screen')
for ax in list(axes.flat)[:3]:ax.legend(fontsize=8)
fig.text(.067,.036,'UART peaks exclude IC clamps. The supply sweep uses an assumed source impedance. The DC sheet solve uses 300 mA at U4 and 50 mA at the display.',fontsize=9)
fig.savefig('SI.png',dpi=155)
