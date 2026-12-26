from look import *
from copy import deepcopy as cp
from uuid import uuid4
from shutil import copy2
def uid():return str(uuid4())
def cut(a,k):
 for i in ls(a,k):a.remove(i)
def label(n,x,y,ang=0):
 s.append(loads(f'(label "{n}"(at {x} {y} {ang})(effects(font(size 1.27 1.27))(justify {"right" if ang else "left"} bottom)))'))
lib=g(s,'lib_symbols')
for r in ['U5','J2','R5','R6']:
 a=next(i for i in ls(s,'symbol') if val(i,'lib_id')=='Keychain:'+r)
 x,y=g(a,'at')[1:3]
 for i in ls(s,'label')+ls(s,'no_connect'):
  X,Y=g(i,'at')[1:3]
  if abs(abs(X-x)-15.24)<.001 and abs(Y-y)<(23 if r=='J2' else 12):s.remove(i)
 s.remove(a);lib.remove(next(i for i in ls(lib,'symbol') if i[1]=='Keychain:'+r));b.remove(f[r])
for i in ls(s,'label')+ls(s,'no_connect'):
 x,y=g(i,'at')[1:3]
 if x==66.04 and y in [78.74,73.66,68.58,63.5]:
  s.remove(i)
  if y>=73:s.append(loads(f'(no_connect(at {x} {y})(uuid {uid()}))'))
  else:label('RX' if y==68.58 else 'TX',x,y)
for a in ls(b,'net'):
 if a[1] in ['/U_P','/U_N','/DM','/DP'] or a[1].startswith('unconnected-(J2-') or 'U0RX' in a[1] or 'U0TX' in a[1]:b.remove(a)
for p in ls(f['U4'],'pad'):
 if p[1] in ['25','26','27','28']:
  n={'25':'unconnected-(U4-USB_DM-Pad25)','26':'unconnected-(U4-USB_DP-Pad26)','27':'/RX','28':'/TX'}[p[1]]
  g(p,'net')[1]=n
for a in ls(b,'segment')+ls(b,'via'):
 n=val(a,'net');x,y=g(a,'at' if str(a[0])=='via' else 'start')[1:3]
 if (x,y) in [(109.3,98),(111.65,98)] or n in ['/DM','/DP','/U_N','/U_P','/CC1','/CC2'] or n=='/VBUS' and x<114 or n=='/GND' and ((x,y) in [(111.8,91.75),(113.7,91.8)] or x<117 and y>97 and str(a[0])=='segment'):b.remove(a)
for a in ls(b,'gr_text'):
 if a[1]=='U5':b.remove(a)
 if a[1]=='REV N':a[1]='REV P'
root=P('/Applications/KiCad/KiCad.app/Contents/SharedSupport')
def stock(cat,name):
 c=loads((root/f'footprints/{cat}.pretty/{name}.kicad_mod').read_text())
 copy2(root/f'3dmodels/{cat}.3dshapes/{name}.step','models')
 g(c,'model')[1]='${KIPRJMOD}/models/'+name+'.step'
 return c
def add(r,name,c,x,y,ang,X,Y,nets):
 h=uid();fp='Keychain:'+c[1]
 P('Keychain.pretty/'+c[1]+'.kicad_mod').write_text(d(c))
 pr=cp(ls(f['J2'],'property'))
 pr[0][2]=r;pr[1][2]=name
 for p in pr:g(p,'uuid')[1]=uid()
 a=[S('footprint'),fp,[S('layer'),'B.Cu'],[S('uuid'),uid()],[S('at'),x,y,ang],*pr,[S('path'),'/'+h]]
 for k in ['attr','fp_line','fp_rect','pad','model']:
  for i in ls(c,k):
   if k=='pad':
    t=g(i,'at');t[2]*=-1;t[3:]=[(ang-(t[3] if len(t)>3 else 0))%360]
    for j,l in enumerate(g(i,'layers')):
     if str(l).startswith('F.'):g(i,'layers')[j]='B.'+l[2:]
    i.append([S('net'),'/'+nets[i[1]]])
   if k.startswith('fp'):
    pass
    g(i,'layer')[1]=val(i,'layer').replace('F.','B.')
    for j in ['start','end']:g(i,j)[2]*=-1
   a.append(i)
 b.append(a)
 z=loads(f'(symbol "Keychain:{r}"(pin_names(offset 0.75))(in_bom yes)(on_board yes))')
 u=loads(f'(symbol(lib_id "Keychain:{r}")(at {X} {Y} 0)(unit 1)(in_bom yes)(on_board yes)(uuid {h}))')
 H=((len(nets)+1)//2)*2.54
 for k,v,dy in [('Reference',r,-H-5.08),('Value',name,-H-2.54),('Footprint',fp,0),('Datasheet','',0)]:
  for obj,xx,yy in [(z,0,0),(u,X,Y)]:
   obj.append(loads(f'(property "{k}" "{v}"(at {xx} {round(yy+dy,4)} 0)(effects(font(size 1.27 1.27))){"(hide yes)" if not dy else ""})'))
 shape=loads(f'(symbol "{r}_1_1"(rectangle(start -10.16 {H})(end 10.16 {-H})(stroke(width 0.254)(type default))(fill(type background))))')
 for j,(num,n) in enumerate(nets.items()):
  dx=15.24 if j%2 else -15.24;dy=round(H-2.54-5.08*(j//2),4)
  pin='BOOT/9' if n=='SCL' else n
  shape.append(loads(f'(pin passive line(at {dx} {dy} {180 if dx>0 else 0})(length 5.08)(name "{pin}"(effects(font(size 1 1))))(number "{num}"(effects(font(size 1 1)))))'))
  label(n,round(X+dx,4),round(Y-dy,4),0 if dx>0 else 180)
  u.append(loads(f'(pin "{num}"(uuid {uid()}))'))
 z.append(shape);lib.append(z)
 u.append(loads(f'(instances(project "Keychain"(path "/{val(s,"uuid")}"(reference "{r}")(unit 1))))'));s.append(u)
add('J2','GCT USB4125-GF-A',stock('Connector_USB','USB_C_Receptacle_GCT_USB4125-xx-x_6P_TopMnt_Horizontal'),110,107.6,180,127,53.34,dict(A9='VBUS',B9='VBUS',A5='CC1',B5='CC2',A12='GND',B12='GND',SH='GND'))
add('D2','PESD5V0S1BA',stock('Diode_SMD','D_SOD-323'),113.65,101.7,0,520.7,175.26,{'1':'VBUS','2':'GND'})
c=loads('(footprint "UART_1x04_P2.54_THT"(version 20241229)(generator pcbnew)(layer "F.Cu")(attr through_hole)(fp_rect(start -1.16 -1.16)(end 8.78 1.16)(stroke(width 0.05)(type solid))(fill none)(layer "F.CrtYd")))')
for j in range(4):c.append(loads(f'(pad "{j+1}" thru_hole {"circle" if j else "rect"}(at {j*2.54} 0)(size 1.75 1.75)(drill 1.0)(layers "*.Cu" "*.Mask"))'))
add('J3','UART 3V3 LOGIC',c,106.2,99,0,205.74,53.34,{'1':'GND','2':'TX','3':'RX','4':'SCL'})
for i,n in enumerate(['G','TX','RX','B9']):
 b.append(loads(f'(gr_text "{n}"(at {106.2+2.54*i} 97.45 0)(layer "B.SilkS")(effects(font(size 0.8 0.8)(thickness 0.13))(justify mirror)))'))
for r,x in [('R3',110.6),('R4',109.4)]:
 g(f[r],'at')[1:]=[x,102,90]
 for p in ls(f[r],'pad'):g(p,'at')[3]=90
def tr(n,w,*pts,l='B'):
 for (x,y),(u,v) in zip(pts,pts[1:]):b.append(loads(f'(segment(start {x} {y})(end {u} {v})(width {w})(layer "{l}.Cu")(net "/{n}"))'))
def via(n,x,y):b.append(loads(f'(via(at {x} {y})(size 0.55)(drill 0.25)(layers "F.Cu" "B.Cu")(net "/{n}"))'))
tr('TX',.16,(111.25,88.45),(111.25,90),(110.6,90.65),(110.6,96.5),(108.74,98.36),(108.74,99))
tr('RX',.16,(111.75,88.45),(111.75,96.8),(111.28,97.27),(111.28,99))
tr('SCL',.16,(116.9,81.3),(117.65,82.05),(117.65,85.2),(114.85,88),(114.85,91.8),(114.05,92.6))
via('SCL',114.05,92.6);tr('SCL',.16,(114.05,92.6),(114.05,98.77),(113.82,99),l='F')
for x,k,dx in [(110.5,'CC1',.1),(109.5,'CC2',-.1)]:tr(k,.2,(x,104.52),(x,103.2),(x+dx,103.1),(x+dx,102.51))
for x in [108.48,111.52]:
 tr('VBUS',.55,(x,104.52),(x,103.35));via('VBUS',x,103.35)
tr('VBUS',.7,(108.48,103.35),(111.52,103.35),l='F')
tr('VBUS',.4,(111.52,103.35),(112.6,102.27),(112.6,101.7),(112.55,101.65),(112.55,96.8),(113.25,96.1),(115.5,96.1))
via('GND',115.35,101.7);tr('GND',.32,(114.7,101.7),(115.35,101.7))
for suffix,obj in [('pcb',b),('sch',s)]:P('Keychain.kicad_'+suffix).write_text(d(obj))
out=cp(lib);out[0]=S('kicad_symbol_lib')
for z in ls(out,'symbol'):z[1]=z[1].split(':')[-1]
out[1:1]=[loads('(version 20250114)'),loads('(generator kicad_symbol_editor)')]
P('Keychain.kicad_sym').write_text(d(out))
