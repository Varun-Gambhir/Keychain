import sys,math,re
from pathlib import Path as P
import sexpdata as sp
from sexpdata import Symbol as S,dumps as d,loads
def ls(a,k):return [i for i in a if isinstance(i,list) and str(i[0])==k]
def g(a,k):return next(iter(ls(a,k)),[None,''])
def val(a,k):return g(a,k)[1]
v=P.cwd().name[-1];o={'S':'Q','T':'R'}[v]
def read(n):return (P('../Rev'+o)/('Keychain.kicad_'+n)).read_text()
b=loads(read('pcb'));s=loads(read('sch'));lib=loads(read('sym'))
f={t[2]:a for a in ls(b,'footprint') for t in ls(a,'property') if t[1]=='Reference'}
moves={"R9":(-.17,-.33),"R10":(.375,0),"C18":(.09,0),"C13":(-.12 if v=="S" else 0,-.21 if v=="S" else -.14),"C14":(0,-.14)}
if v=="S":moves.update(R8=(-.32,-.1),C15=(.09,.16),L1=(0,.15),C10=(.58,-.16))
else:moves.update(C9=(-.61,.155),C10=(-.23,0),C11=(0,-.17))
for a in ls(b,"via"):
 if g(a,"at")[1:]==[116.3,96]:g(a,"at")[1:]=[116.58,96.25]
if v=="T":
 for a in ls(b,"segment"):
  if val(a,"net")=="/VINTA":b.remove(a)
 for x,y,X,Y in [(108.55,88.15,107.68,88.15),(107.68,88.15,107.31,88.52),(107.31,88.52,106.94,88.52)]:b.append(loads(f'(segment(start {x} {y})(end {X} {Y})(width 0.16)(layer "B.Cu")(net "/VINTA"))'))
for t in ls(b,'gr_text'):
 if t[1]=='REV '+o:t[1]='REV '+v
for a in ls(b,'segment'):
 if val(a,'layer')!='B.Cu':continue
 t=g(a,'start')
 if t[1:]==[113.9,81.2]:b.remove(a)
 if t[1:]==[103.7,82.4]:t[1]=103.14
 if v=='S' and t[1:]==[110,82.4]:t[1]=110.58
 if v=='T':
  for k in ['start','end']:
   t=g(a,k)
   if t[2]==89.16:t[2]=89.29;t[1]+=.13 if t[1]<106 else -.13
moves.update(C14=(-.91,-.14),L2=(-.48,0),R1=(0,.16))
if v=='S':moves.update(C7=(-1.27,0),C13=(-.1,-.21))
else:moves.update(C13=(.31,-.08))
def trace(n,x,y,u,z,w=.18):
 b.append(loads(f'(segment(start {x} {y})(end {u} {z})(width {w})(layer "B.Cu")(net "/{n}"))'))
for a in ls(b,'segment'):
 x,y=g(a,'start')[1:]
 if (x,y)==(104.6,93.3):b.remove(a);continue
 if (x,y)==(103.525,87.75) and val(a,"layer")=="B.Cu":g(a,"end")[1]=105.64
 if (x,y)==(105.6,87.75) or v=='T' and (x,y)==(107.4,87.75) or v=='S' and (x,y)==(105.65,93.25):b.remove(a)
trace('ANT',104.69,87.75,104.69,87.41)
trace('RF',106.60,87.75,106.92,87.75)
if v=='T':trace('RF',107.71,87.75,107.71,87.47)
else:trace('XT',105.65,93.25,104.57,93.3)

for r,a in f.items():
 if r=="R1":g(a,"at")[2]=102.16
 if not re.match('Keychain:[CLR]_0[24]0',a[1]):continue
 if v=="S" and r=="C9":continue
 rf=r in ['C13','C14','L2']
 code=('R' if r=='L2' and v=='T' else r[0])+'_'+('0402_1005' if rf else '0603_1608')+'Metric'
 name=code+'_Compact'
 x,y,*rot=g(a,'at')[1:];rot=rot[0] if rot else 0
 dx,dy=moves.get(r,(0,0));g(a,'at')[1:3]=[round(x+dx,4),round(y+dy,4)]
 off,w,h=(.48,.5,.54) if rf else (.74,.74,.82)
 q=loads(f'(footprint "{name}" (version 20241229)(generator pcbnew)(layer "F.Cu")(attr smd)(model "${{KIPRJMOD}}/models/{code}.step"(offset(xyz 0 0 0))(scale(xyz 1 1 1))(rotate(xyz 0 0 0))))')
 a[1]='Keychain:'+name
 for ob in ls(s,'symbol')+ls(g(s,'lib_symbols'),'symbol')+ls(lib,'symbol'):
  if any(p[1]=='Reference' and p[2]==r for p in ls(ob,'property')):
   for p in ls(ob,'property'):
    if p[1]=='Footprint':p[2]=a[1]
 nets={p[1]:val(p,'net') for p in ls(a,'pad')}
 a[:]=a[:2]+[t for t in a[2:] if str(t[0]) in ['layer','uuid','at','property','path']]
 a.extend(q[5:])
 for j in [1,2]:
  p=loads(f'(pad "{j}" smd roundrect(at {off*(2*j-3)} 0)(size {w} {h})(layers "F.Cu" "F.Mask" "F.Paste")(roundrect_rratio 0.2))')
  q.append(p)
 P('Keychain.pretty/'+name+'.kicad_mod').write_text(d(q))
 for p in ls(q,'pad'):
  g(p,'at').append(rot);g(p,'layers')[1:]=['B.Cu','B.Mask','B.Paste'];p.append([S('net'),nets[p[1]]]);a.append(p)
shifts={(104.95,86.75):(104.15,86.45),(115.9,94.4):(115.85,94.16),(113.9,80.5):(113.9,79.91),(109.3,101.5):(109.3,100.62)}
if v=='S':
 shifts.update({(105.4,85.8):(105.22,85.96),(105.6,82.3):(105.44,82.24),(105.5,81):(105.26,81),(103.9,93.3):(102.37,93.3),(110.75,82.5):(111.26,82.5),(110.75,81.4):(111.31,81.15),(114.4,83.7):(114.2,83.7),(116.8,83.7):(117.08,83.7),(103,82.4):(102.4,82.4),(109.7,96.15):(109.98,96.15),(116.8,84.9):(117.08,84.9)})
else:shifts.update({(107.4,86.1):(106.69,85.8),(105.62,88.43):(104.57,88.58),(109.1,86.25):(109.08,86.32),(115.28,86.78):(115.28,86.66),(115.98,89.35):(116.15,89.35)})
for a in ls(b,'segment')+ls(b,'via'):
 if v=='S' and g(a,'start')[1:]==[107.4,87.75]:b.remove(a);continue
 for k in ['at','start','end']:
  t=g(a,k)
  if tuple(t[1:]) in shifts:t[1:]=shifts[tuple(t[1:])]

b.append(loads('(segment(start 113.9 79.91)(end 113.73 80.63)(width 0.22)(layer "B.Cu")(net "/3V3"))'))
for n,z in [('pcb',b),('sch',s),('sym',lib)]:P('Keychain.kicad_'+n).write_text(d(z))
