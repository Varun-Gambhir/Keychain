from look import *
from copy import deepcopy as cp
from uuid import uuid4
def cut(a,k):
 for i in ls(a,k):a.remove(i)
lib=g(s,'lib_symbols')
sy={val(i,'lib_id').split(':')[-1]:i for i in ls(s,'symbol')}
defs={i[1].split(':')[-1]:i for i in ls(lib,'symbol')}
def prop(obj,key):return next(i for i in ls(obj,'property') if i[1]==key)
def setvalue(r,v):
 for obj in (sy[r],defs[r],f[r]):prop(obj,'Value')[2]=v
def wipe(r):
 x,y=g(sy[r],'at')[1:3]
 for p in ls(g(defs[r],'symbol'),'pin'):
  dx,dy=g(p,'at')[1:3]
  for l in ls(s,'label')+ls(s,'no_connect'):
   X,Y=g(l,'at')[1:3]
   if abs(x+dx-X)+abs(y-dy-Y)<.001:s.remove(l)
def connect(r,nets):
 x,y=g(sy[r],'at')[1:3]
 for p in ls(g(defs[r],'symbol'),'pin'):
  dx,dy=g(p,'at')[1:3];n=val(p,'number');label=nets.get(n)
  X,Y=round(x+dx,4),round(y-dy,4)
  if label:s.append(loads(f'(label "{label}"(at {X} {Y} {180 if dx<0 else 0})(effects(font(size 1.27 1.27))(justify {"right" if dx<0 else "left"} bottom)))'))
  else:s.append(loads(f'(no_connect(at {X} {Y})(uuid {uuid4()}))'))
  net='/'+label if label else f'unconnected-({r}-{val(p,"name")}-Pad{n})'
  for q in ls(f[r],'pad'):
   if q[1]==n:
    cut(q,'net');q.append([S('net'),net])
def move(r,x,y,t=0):
 a=f[r];g(a,'at')[1:]=[x,y,t]
 for p in ls(a,'pad'):g(p,'at')[3:]=[t]
for r in 'R7 R8 L1 L3 C7 C8 C15 C16 C17'.split():
 wipe(r);lib.remove(defs[r]);s.remove(sy[r]);b.remove(f[r]);del f[r]
for r,v in {'U4':'CH592F','Y1':'32MHz 10pF','C13':'DNP','C14':'DNP','L2':'0R','C9':'470n','C11':'1u','TP1':'RST','J3':'UART1 ISP'}.items():setvalue(r,v)
for r,nn in {'J3':'GND TX RX BOOT','TP1':'RST','C9':'VINTA GND','C10':'VDC GND','C11':'VDC GND','C12':'3V3 GND'}.items():
 wipe(r);connect(r,{str(i+1):n for i,n in enumerate(nn.split())})
g(ls(g(defs['J3'],'symbol'),'pin')[3],'name')[1]='PB22'
wipe('U4')
names='PA11 PA10 VDCID VSW VDD33 PA8 PA9 PB15 PB14 PB13 PB12 PB11 PB10 PB7 PB4 PB23 PB22 X32MO X32MI VINTA ANT VDCIA PA4 PA5 PA15 PA14 PA13 PA12 GND'.split()
nn={str(k):v for k,v in {3:'VDC',4:'VDC',5:'3V3',6:'RX',7:'TX',16:'RST',17:'BOOT',18:'XN',19:'XT',20:'VINTA',21:'RF',22:'VDC',23:'KEY',24:'SDA',25:'SCL',0:'GND'}.items()}
pkg='CH592F_QFN28_4x4_P0.4_EP2.7'
for obj in (sy['U4'],defs['U4']):prop(obj,'Footprint')[2]='Keychain:'+pkg
shape=g(defs['U4'],'symbol');cut(shape,'pin');cut(sy['U4'],'pin')
q=loads(f'(footprint "{pkg}"(version 20241229)(generator pcbnew)(layer "F.Cu")(attr smd)(fp_rect(start -2.5 -2.5)(end 2.5 2.5)(stroke(width 0.05)(type solid))(fill none)(layer "F.CrtYd"))(fp_rect(start -2 -2)(end 2 2)(stroke(width 0.1)(type solid))(fill none)(layer "F.Fab"))(fp_circle(center -2.55 -1.72)(end -2.43 -1.72)(stroke(width 0.1)(type solid))(fill yes)(layer "F.SilkS"))(model "${{KIPRJMOD}}/models/{pkg}.step"(offset(xyz 0 0 0))(scale(xyz 1 1 1))(rotate(xyz 0 0 0))))')
for j,name in enumerate(names):
 n=str((j+1)%29);x=-15.24 if j<15 else 15.24;y=round(35.56-5.08*(j%15),2)
 shape.append(loads(f'(pin passive line(at {x} {y} {0 if x<0 else 180})(length 5.08)(name "{name}"(effects(font(size 1 1))))(number "{n}"(effects(font(size 1 1)))))'))
 sy['U4'].append(loads(f'(pin "{n}"(uuid {uuid4()}))'))
 if j<28:
  w=round(.4*(j%7-3),2)
  X,Y=[(-1.95,w),(w,1.95),(1.95,-w),(-w,-1.95)][j//7]
  size='0.70 0.20' if j//7%2==0 else '0.20 0.70'
  q.append(loads(f'(pad "{n}" smd rect(at {X} {Y})(size {size})(layers "F.Cu" "F.Paste" "F.Mask"))'))
q.append(loads('(pad "0" smd rect(at 0 0)(size 2.7 2.7)(layers "F.Cu" "F.Mask"))'))
for x in [-.65,.65]:
 for y in [-.65,.65]:q.append(loads(f'(pad "" smd rect(at {x} {y})(size 1.05 1.05)(layers "F.Paste"))'))
P('Keychain.pretty/'+pkg+'.kicad_mod').write_text(d(q))
a=f['U4'];a[1]='Keychain:'+pkg
a[:]=a[:2]+[t for t in a[2:] if str(t[0]) in ['layer','uuid','at','property','path']]
for v in q[5:]:
 if str(v[0])=='pad':
  g(v,'at')[2]*=-1
  for j,l in enumerate(g(v,'layers')):
   if j:g(v,'layers')[j]=l.replace('F.','B.')
 if str(v[0]).startswith('fp'):
  g(v,'layer')[1]=val(v,'layer').replace('F.','B.')
  for k in ['center','start','end']:
   if ls(v,k):g(v,k)[2]*=-1
 a.append(v)
move('U4',110.5,88.95,180);connect('U4',nn)
for i,t in enumerate(['PCB antenna / PA4 wake switch','BLE / PA5 SDA / PA15 SCL','USB and battery feed SYS through D1 and Q1.','Protected single-cell LiPo only.','REV R    /    WCH CH592F','J3 UART1 ISP   /   PB22 low at power-up','JP1 connects the regulated rail. Keep DCDC disabled.','RF and crystal loading require bench tuning.']):ls(s,'text')[i][1]=t
for t in ls(b,'gr_circle'):
 if g(t,'center')[1] in [106.2,108.5,110]:b.remove(t)
for t in ls(b,'gr_text'):
 if t[1] in ['40M','EN','U4']:b.remove(t)
 else:t[1]={'REV Q':'REV R','B9':'B22','BOOT':'SCL','ESP32-C3FH4':'CH592F','4 MB':'BLE'}.get(t[1],t[1])
for n,x,y in [('RST',104,96),('32M',107.4,95.45),('U4',110.5,92.35)]:
 b.append(loads(f'(gr_text "{n}"(at {x} {y} 0)(layer "B.SilkS")(effects(font(size .8 .8)(thickness .13))(justify mirror)))'))
for a in ls(b,'segment')+ls(b,'via'):
 v=str(a[0])=='via';x,y=g(a,'at' if v else 'start')[1:3];n=val(a,'net')
 if (n in ['/IO2','/ANA','/XP','/EN','/VSP','/XT','/XN','/TX','/RX'] or
  n=='/GND' and 79.4<y<97 and x<117 and not (x>=115 and y>93 or y<80 or y==87.25 or x==102.8 or x==103.85 or x==104.95) or
  n=='/3V3' and ((x<113.9 and y>79) or (x==114.05 and y==80.35) or (x==114.4 and y==83.7) or (x==113.9 and y==80.5 and not v) or x==115.1 or x==115.84 or (x==118.3 and not v and g(a,'end')[1]==115.84)) or
  n=='/RF' and x==107.4 or n=='/SCL' and (y>82.75 or x==114.75 or x==112.55 or x==117.65 or x==116.9) or
  n=='/SDA' and x<=112.25 or n=='/SDA' and x==114 and y==82.2):b.remove(a)
def tr(n,*pts,w=.16,l='B'):
 for (x,y),(u,v) in zip(pts,pts[1:]):b.append(loads(f'(segment(start {x} {y})(end {u} {v})(width {w})(layer "{l}.Cu")(net "/{n}"))'))
def via(n,x,y):b.append(loads(f'(via(at {x} {y})(size 0.5)(drill 0.25)(layers "F.Cu" "B.Cu")(net "/{n}"))'))
move('C13',107.4,87.07,90)
move('C9',106.69,88.43,180)
move('C10',108.35,85.65,180)
move('C11',114.8,87.54)
move('C12',114.8,89.35)
move('Y1',105,91.65)
move('TP1',104,94.6)
tr('RF',(107.4,87.75),(107.4,87.39),w=.2)
tr('VINTA',(108.55,88.15),(107.45,88.15),(107.17,88.43),w=.18)
tr('XT',(108.55,88.55),(107.97,88.55),(107.36,89.16),(105.54,89.16),(103.9,90.8))
tr('XN',(108.55,88.95),(108.03,88.95),(107.2,89.78),(107.2,91.4),(106.1,92.5))
tr('BOOT',(108.55,89.35),(108.1,89.35),(107.60,89.85),(107.60,90.45),(107.71,90.56),(107.71,90.81))
via('BOOT',107.71,90.81)
tr('BOOT',(107.71,90.81),(107.71,91.40),(113.82,97.51),(113.82,99),l='F')
tr('RST',(108.55,89.75),(108.16,89.75),(107.97,89.94),(107.97,90.35),(108.42,90.8),(108.42,92.98),(106.8,94.6),(104,94.6))
tr('TX',(112.45,90.15),(112.84,90.15),(113.07,90.38),(113.07,92.15),(108.74,96.48),(108.74,99))
tr('RX',(112.45,89.75),(112.92,89.75),(113.42,90.25),(113.42,94.1),(111.28,96.24),(111.28,99))
tr('KEY',(109.7,87),(109.7,85.4),(108.55,84.25))
tr('SDA',(110.1,87),(110.1,85.1),(113,82.2),(114,82.2))
tr('SCL',(110.5,87),(110.5,85.3),(113.07,82.73),(114.77,82.73),(115.3,82.2))
tr('VDC',(109.3,87),(109.3,86.7),(109.1,86.5),(109.1,85.92),(108.83,85.65),w=.2)
via('VDC',109.1,86.25)
tr('VDC',(109.1,86.25),(114.32,86.25),l='F',w=.4)
via('VDC',114.32,86.25)
tr('VDC',(114.32,86.25),(114.32,87.54),w=.38)
tr('VDC',(112.45,88.55),(113.31,88.55),(114.32,87.54),w=.2)
tr('VDC',(112.45,88.95),(112.94,88.95),(113.34,88.55),w=.2)
tr('3V3',(112.45,89.35),(114.32,89.35),w=.2)
tr('3V3',(114.32,89.35),(114.32,88.76),(114.92,88.16),(115.86,88.16),(116.3,87.72),(116.3,84.16),w=.22)
via('3V3',116.3,84.16);tr('3V3',(116.3,84.16),(116.3,82.26),(118.3,82.26),l='F',w=.5)
for x,y in [(110,88.7),(111,88.7),(110,89.6),(111,89.6),(107.87,84.86),(107.4,86.1),(105.62,88.43),(115.28,86.78),(115.98,89.35),(103,92.5),(105.9,89.82),(109.45,93.85)]:via('GND',x,y)
ae=P('Keychain.pretty/BottomIFA.kicad_mod')
stock=loads((P('../RevQ')/ae).read_text())
for ob in [stock,f['AE1']]:
 for rect in ls(ob,'fp_rect'):
  for k in ['start','end']:
   v=g(rect,k)
   if v[1]>11:v[1]=round(v[1]+.19,4)
ae.write_text(d(stock))
for suffix,obj in [('pcb',b),('sch',s)]:P('Keychain.kicad_'+suffix).write_text(d(obj))
out=cp(lib);out[0]=S('kicad_symbol_lib')
for z in ls(out,'symbol'):z[1]=z[1].split(':')[-1]
out[1:1]=[loads('(version 20250114)'),loads('(generator kicad_symbol_editor)')]
P('Keychain.kicad_sym').write_text(d(out))
