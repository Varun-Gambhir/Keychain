from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
exec(open('sweep.py').read().split("for v in 'UV'")[0])
for v in 'UV':
 b=sp.loads(P('../Rev'+v+'/Keychain.kicad_pcb').read_text())
 planes={}
 for layer in ('F.Cu','B.Cu'):
  planes[layer]=unary_union([Polygon([xy[1:]for xy in ls(g(z,'pts'),'xy')]).buffer(0) for a in ls(b,'zone') for z in ls(a,'filled_polygon') if val(z,'layer')==layer and val(a,'net')=='/GND'])
 for n in ('ANT','RF','TX','RX','SCL','SDA','XT','XN','XP'):
  length=covered=0;maxmissing=0
  for a in ls(b,'segment'):
   if val(a,'net')!='/'+n:continue
   layer='B.Cu' if val(a,'layer')=='F.Cu' else 'F.Cu'
   pa=g(a,'start')[1:];pb=g(a,'end')[1:];L=math.dist(pa,pb)
   m=math.ceil(L/.05);length+=L;missing=0
   for i in range(m):
    if planes[layer].covers(Point([x+(y-x)*(i+.5)/m for x,y in zip(pa,pb)])):
     covered+=L/m;missing=0
    else:missing+=L/m;maxmissing=max(missing,maxmissing)
  if length:print(v,n,'mm %.2f plane %.1f%% longest local gap %.2f mm'%(length,100*covered/length,maxmissing))
