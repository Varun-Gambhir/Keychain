from shapely.geometry import Point,LineString
from pathlib import Path
from itertools import combinations
from collections import Counter
import re
for folder in ['../Robu-4up/positive','Panel/positive']:
 holes=[]
 for f in Path(folder).glob('*.drl'):
  s=f.read_text()
  tools={t:float(d) for t,d in re.findall(r'T(\d+)C([\d.]+)',s)}
  for line in s.splitlines():
   if re.fullmatch('T[0-9]+',line):d=tools[line[1:]]
   if not line.startswith('X'):continue
   pts=[tuple(map(float,x)) for x in re.findall(r'X([\d.]+)Y([\d.]+)',line)]
   holes.append((LineString(pts) if len(pts)>1 else Point(pts[0]),d))
 gaps=[(a.distance(b)-(d+e)/2,a.wkt,b.wkt) for (a,d),(b,e) in combinations(holes,2)]
 print(folder,len(holes),Counter(d for a,d in holes),'minimum edge gap',min(gaps),'overlaps',sum(g[0]<0 for g in gaps))
 if folder.startswith('Panel'):assert min(gaps)[0]>.19
