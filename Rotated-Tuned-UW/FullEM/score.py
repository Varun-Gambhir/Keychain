import numpy as np,sys,glob
def metrics(file):
 f,d,r,x=np.loadtxt(file,delimiter=',').T;z=r+1j*x
 R=35 if 'U' in file else 50
 y=20*np.log10(abs((z-R)/(z+R)))
 i=np.argmin(y[1000:1800])+1000
 print(file,int(f[i]),np.round([y[i],y[1402],y[1440],y[1480],max(y[1402:1481]),r[1440],x[1440]],2))
for file in sorted(glob.glob('*/s11.csv')+glob.glob('base*.csv')):metrics(file)
