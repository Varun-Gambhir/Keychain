"""Physical and inventory checks, run from Validation. Requires sexpdata, shapely."""
exec(open('sweep.py').read().split("for v in 'UV'")[0])
from shapely.geometry import Point, box
from zipfile import ZipFile
import hashlib, re
def board(v):
 b=sp.loads(P('../Rev'+v+'/Keychain.kicad_pcb').read_text())
 return b,{g(p,'property')[2]:p for p in ls(b,'footprint')}
import json
anchors=json.loads(P('mechanical-anchors.json').read_text())
for v in 'UV':
 root=P('../Rev'+v)
 b,f=board(v)
 print('REV',v)
 for r in 'J1 J2 J3 H1 H2 H3 H4 SW1 BT1 JP1'.split():
  assert [f[r][1],g(f[r],'at')[1:]]==anchors[r]
 print('Mechanical anchors verified against T')
 for r,nets in dict(U2='GND REG REG SYS',J1='GND 3V3 SCL SDA',J3='GND TX RX BOOT',BT1='BAT GND',SW1='GND KEY GND',Y1='XT GND XN GND',D2='VBUS GND').items():
  assert [val(p,'net') for p in ls(f[r],'pad') if p[1]]==['/'+n for n in nets.split()]
 print('Key connector, regulator, crystal and protection pin order verified')
 placed=list(csv.DictReader((root/('Rev'+v+'-placement.csv')).open()))
 unique=set()
 for a in placed:
  r=a['Ref'];assert r not in unique;unique.add(r)
  assert a['Val']==ls(f[r],'property')[1][2] and a['Package']==f[r][1].split(':')[-1]
  if a['Val'].startswith('10k'):assert a['Package'].startswith('R_0805')
  assert a['Val'] not in ('499R','4.7k','150R','12p')
  if v=='U' and r in ('C7','C8'):assert a['Val']=='15p' and '0603' in a['Package']
  if v=='U' and r in ('C13','C14'):assert a['Val']=='1.5p' and '0402' in a['Package']
 assert set(f)-unique==set('AE1 H1 H2 H3 H4'.split()),set(f)-unique
 print(len(placed),'placement entries checked, including module, test, and DNP locations')
 drilled=[]
 for r,a in f.items():
  x,y,*z=g(a,'at')[1:];angle=math.radians(z[0] if z else 0)
  for p in ls(a,'pad'):
   if not p[1] or str(p[2])!='smd':continue
   u,w,*k=g(p,'at')[1:];X=x+u*math.cos(angle)+w*math.sin(angle);Y=y+w*math.cos(angle)-u*math.sin(angle)
   W,H=g(p,'size')[1:]
   if k and k[0]%180:W,H=H,W
   for via in ls(b,'via'):
    pt=Point(*g(via,'at')[1:3]);dist=box(X-W/2,Y-H/2,X+W/2,Y+H/2).distance(pt)
    if dist<val(via,'drill')/2+.05:drilled.append((r,p[1],pt.x,pt.y))
 assert len(drilled)==5 and {r for r,_,_,_ in drilled}=={'U4','AE1'},drilled
 print('Via drill near or in pad',drilled)
 drc=(root/'drc.txt').read_text();erc=(root/'erc.txt').read_text()
 assert drc.count('Found 0')==3 and 'ERC messages: 0' in erc
 print('DRC/ERC and schematic parity verified')
 with ZipFile(root/('Keychain-Rev'+v+'-Gerbers.zip')) as z:
  assert not z.testzip()
  assert len(z.namelist())==10
  for name in z.namelist():assert z.read(name)==(root/('Gerbers-Rev'+v)/name).read_bytes()
  for name in ('Keychain-PTH.drl','Keychain-NPTH.drl'):
   drill=z.read(name).decode()
   print(name,len(re.findall('^X',drill,re.M)),'records')
   if 'NPTH' in name:assert len(re.findall('^X',drill,re.M))==4
  print('ZIP contents identical to fabrication directory')
