from look import *
for a in ls(b,'segment')+ls(b,'via'):
 x=g(a,'start')[1:]+g(a,'end')[1:] if str(a[0])=='segment' else g(a,'at')[1:]
 if val(a,'net') in ['/3V3','/KEY','/SDA','/SCL'] or val(a,'net')=='/GND' and x[0]<118 and 75<x[1]<98:print(val(a,'net'),val(a,'layer')[:1],*x)
for i in ['R9','R10','R11','Y1','J1','TP1','TP2','C5','C6','C13','L2']:
 print(i,g(f[i],'at')[1:],[(p[1],*g(p,'at')[1:3],val(p,'net')) for p in ls(f[i],'pad')])
