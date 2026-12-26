from gerbonara.utils import MM
from gerbonara import GerberFile,ExcellonFile
from collections import Counter
from pathlib import Path
for path in sorted(Path('positive').glob('*')):
 ext=path.name.split('UW4-')[1]
 if path.suffix in ('.gbrjob','.gm1','.gbr'):continue
 def load(f,dx,dy=0):
  a=(ExcellonFile if f.suffix=='.drl' else GerberFile).open(f)
  out=Counter()
  for o in a.objects:
   for p in o.to_primitives(unit=MM):
    (x,y),(u,v)=p.bounding_box()
    out[type(p).__name__,p.polarity_dark,*(round(q,4 if ext.endswith("gbo") else 5)for q in (x+dx-98.6,y-dy+152,u+dx-98.6,v-dy+152))]+=1
  return out
 a=load(path,98.6,152);b=load(Path('U/Keychain-'+ext),0)+load(Path('W/Keychain-'+ext),36.8)+load(Path('U/Keychain-'+ext),0,41)+load(Path('W/Keychain-'+ext),36.8,41)
 print(ext,a.total(),(a-b).total(),(b-a).total())
 if a!=b:print(list((a-b).keys())[:1],list((b-a).keys())[:1])
 if ext.endswith(('gtl','gbl')):print('clearance',min(max(i[2]-36.8,36.8-i[4])for i in a))

 if ext.endswith(("gtl","gbl")):print("horizontal",min(max(i[3]-41,41-i[5])for i in a))
