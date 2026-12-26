from gerbonara import GerberFile,ExcellonFile
from pathlib import Path
from math import hypot
from collections import Counter
import json
p=Path('positive')
vias=[(o.x,o.y) for o in ExcellonFile.open(p/'UW4-PTH.drl').objects if o.aperture.diameter==.25]
assert len(vias)==328
def dist(pt,r):
 x,y=pt;a,b,c,d=r
 return hypot(max(0,a-x,x-c),max(0,b-y,y-d))-.125
def bound(o):
 (a,b),(c,d)=o.bounding_box();return [a,b,c,d]
masks=[[bound(o) for o in GerberFile.open(p/f'UW4-{s}_Mask.g{e}').objects] for s,e in [('F','ts'),('B','bs')]]
for m in masks:
 gaps=[(round(min(dist(pt,r) for r in m),4),pt) for pt in vias]
 print('min bounding clearance',min(gaps),'possible overlaps',[g for g in gaps if g[0]<=0][:10])
data=[]
for x,y in [(11.9,62.85),(48.7,63.05),(11.9,21.85),(48.7,22.05)]:
 centers=[pt for pt in vias if abs(pt[0]-x)<1.4 and abs(pt[1]-y)<1.4]
 rects=[[a-x,b-y,c-x,d-y] for a,b,c,d in masks[1] if abs((a+c)/2-x)<2.2 and abs((b+d)/2-y)<2.2]
 windows=[r for r in rects if abs(r[0])<1 and abs(r[2])<1 and abs(r[1])<1.45 and abs(r[3])<1.45]
 gaps=[min(dist(pt,r) for r in m) for pt in centers for m in masks]
 print(x,y,len(centers),len(windows),round(min(gaps),4))
 assert len(centers)==len(windows)==4 and min(gaps)>.1649
 data.append([rects,[(a-x,b-y) for a,b in centers]])
Path('openings.json').write_text(json.dumps(data))
