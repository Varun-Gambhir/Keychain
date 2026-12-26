import numpy as np,re,csv
from pathlib import Path
rows=[['run','end target reached','last sampled energy dB','max BLE change dB removing last 20 percent','max impedance change ohm','unused copper warnings']]
for p in sorted(Path('.').glob('[UW]*hood*')):
 if 'preview' in p.name or not (p/'s11.csv').exists():continue
 text=Path(str(p)+'.log').read_text()
 if 'Time for ' not in text:continue
 f=np.arange(2402,2481)
 def transform(fn,frac):
  a=np.loadtxt(p/fn,comments='%')
  t,y=a[:round(len(a)*frac)].T
  return np.exp(-2j*np.pi*1e6*f[:,None]*t)@y
 def Z(frac):return transform('port_ut_1',frac)/transform('port_it_1',frac)
 z=Z(1);z8=Z(.8)
 a=np.loadtxt(p/'s11.csv',delimiter=',')[1402:1481]
 assert max(abs(z-a[:,2]-1j*a[:,3]))<.03
 ref=35 if p.name[0]=='U' else 50
 def db(z):return 20*np.log10(abs((z-ref)/(z+ref)))
 rows.append([p.name,'end-criteria of -50dB reached' in text,re.findall(r'Energy: .*?\((- *[\d.]+)dB',text)[-1],round(max(abs(db(z)-db(z8))),3),round(max(abs(z-z8)),3),text.count('Unused primitive')])
with open('stability.csv','w') as file:csv.writer(file).writerows(rows)
