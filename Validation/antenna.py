from pathlib import Path
import ast,hashlib
from gerbonara import GerberFile
for v in 'UV':
 p=Path('../Rev'+v)
 g=p/('Gerbers-Rev'+v)/'Keychain-F_Cu.gtl'
 rects=[]
 for o in GerberFile.open(g).objects:
  for primitive in o.to_primitives():
   (x,b),(u,y)=primitive.bounding_box()
   if type(primitive).__name__=='ArcPoly' and y<=-105.09 and x>=116.69 and u<=131.55 and b>=-110.01:
    rects.append(tuple(round(t,4) for t in (x-99.3,-y-70,u-99.3,-b-70)))
 assert len(rects)==12
 for log in ['board-hood-tuned-single-ultra','board-hood-tuned-single-dense','board-hood-tuned-single-lowDk-fine','board-hood-tuned-single-highDk-fine']:
  assert sorted(ast.literal_eval((Path('../RevU/EM')/(log+'.log')).read_text().splitlines()[0]))==sorted(rects)
 print(v,g.name,hashlib.sha256(g.read_bytes()).hexdigest(),'12 radiator polygons match all four cases')
 (p/'EM/input/Keychain-F_Cu.gtl').write_bytes(g.read_bytes())
