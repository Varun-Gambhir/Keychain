import sexpdata as sp
from sexpdata import Symbol as S,dumps as d,loads
from pathlib import Path as P
def ls(a,k):return [i for i in a if isinstance(i,list) and str(i[0])==k]
def g(a,k):return next(iter(ls(a,k)),[None,''])
def val(a,k):return g(a,k)[1]
def read(n):return loads(P('../RevQ/Keychain.kicad_'+n).read_text())
b=read('pcb');s=read('sch')
f={valx[2]:a for a in ls(b,'footprint') for valx in ls(a,'property') if valx[1]=='Reference'}
if __name__=='__main__':
 for i in ['U4','J2','U5']:
  print(i,g(f[i],'at'),[(p[1],*g(p,'at')[1:3],val(p,'net')) for p in ls(f[i],'pad') if p[1]])
 for a in ls(b,'segment')+ls(b,'via'):
  x=g(a,'start')[1:]+g(a,'end')[1:] if str(a[0])=='segment' else g(a,'at')[1:]
  if val(a,'net') in ['/VBUS','/CC1','/CC2','/SCL'] or 104<x[0]<117 and 86<x[1]<98 and val(a,'net') not in ['/DP','/DM','/U_N','/U_P']:print(val(a,'net'),val(a,'layer')[:1],*x)
