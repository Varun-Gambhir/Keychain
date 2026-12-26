import sexpdata as sp,uuid
from pathlib import Path
def key(q):return str(q[0]) if type(q)==list else ''
def get(a,k):return next(t for t in a if key(t)==k)
def visit(a,r,dx):
 k=key(a)
 if k=='uuid':a[1]=str(uuid.uuid5(uuid.NAMESPACE_URL,r+a[1]))
 if k=='net' and a[1]:a[1]='/'+r+'/'+a[1].lstrip('/')
 if k=='xy':a[2]=round(a[2]+dy,6);a[1]=round(a[1]+dx,6)
 for t in a:
  if type(t)==list:visit(t,r,dx)
out=[sp.Symbol('kicad_pcb')]
for r,dx,dy in [('U',0,0),('W',36.8,0),('U',0,41),('W',36.8,41)]:
 tag=r+str(1+dy//41)
 b=sp.loads(Path('../Rev'+r+'/Keychain-Rev'+r+'.kicad_pcb').read_text())
 for a in b[1:]:
  k=key(a)
  if k not in ['footprint','segment','via','zone','gr_arc','gr_line','gr_circle','gr_text']:
   if r=='U' and not dy:out.append(a)
   continue
  if k=='gr_arc' and ((get(a,'mid')[2]>90)!=(dy>0)):continue
  if k=='gr_arc' and ((get(a,'mid')[1]>117)==(r=='U')):continue
  if k=='gr_line':
   u,v=get(a,'start'),get(a,'end')
   if u[2]==v[2]:
    if r=='W' or (u[2]==111)!=(dy>0):continue
    v[1]=169.95
   elif dy or (u[1]>117)==(r=='U'):continue
   else:
    for q in (u,v):
     if q[2]>90:q[2]+=41
  if k=='footprint':
   get(a,'property')[2]=tag+'_'+get(a,'property')[2]
   a[:]=[i for i in a if key(i)!='path']
  for t in a:
   if key(t) in ['at','start','end','mid','center']:t[1]=round(t[1]+dx,6);t[2]=round(t[2]+dy,6)
  visit(a,tag,dx)
  out.append(a)
get(out,'layers').append(sp.loads('(39 "User.1" user "V-CUT")'))
out.append(sp.loads('(gr_line (start 135.4 70)(end 135.4 152)(stroke (width 0.05)(type default))(layer "User.1")(uuid "'+str(uuid.uuid4())+'"))'))
out.append(sp.loads('(gr_line (start 98.6 111)(end 172.2 111)(stroke (width 0.05)(type default))(layer "User.1")(uuid "'+str(uuid.uuid4())+'"))'))
Path('Robu-UW.kicad_pcb').write_text(sp.dumps(out))
