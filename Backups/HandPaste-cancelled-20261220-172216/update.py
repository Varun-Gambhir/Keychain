from pathlib import Path as P
import sexpdata as sp,uuid
def ls(a,k):return [i for i in a if isinstance(i,list) and str(i[0])==k]
def g(a,k):return ls(a,k)[0]
def change(a,board):
 ep=next(p for p in ls(a,'pad') if p[1] and g(p,'size')[1]>2)
 h=g(ep,'size')[1]/2
 g(ep,'size')[2 if v=='U' else 1]=1.76
 side='B' if board else 'F'
 g(ep,'layers')[1:]=[side+'.Cu']
 for p in ls(a,'pad'):
  if not p[1]:a.remove(p)
 for left,right in [(-.86,-.10),(.10,.86)]:
  for top,bottom in [(-h,-.10),(.10,h)]:
   x,y=(left+right)/2,(top+bottom)/2
   w,l=right-left,bottom-top
   if v=='U':x,y,w,l=y,x,l,w
   rot= (270 if v=='U' else 180) if board else 0
   uid=f'(uuid "{uuid.uuid4()}")' if board else ''
   a.append(sp.loads(f'(pad "" smd rect (at {x:.5f} {y:.5f} {rot}) (size {w:.5f} {l:.5f}) (layers "{side}.Mask" "{side}.Paste") {uid})'))
for v in 'UW':
 p=P('Rev'+v); f=p/'Keychain.kicad_pcb'
 b=sp.loads((P('../..')/f).read_text())
 a=next(i for i in ls(b,'footprint') if g(i,'property')[2]=='U4')
 lib=p/'Keychain.pretty'/(a[1].split(':')[1]+'.kicad_mod')
 m=sp.loads((P('../..')/lib).read_text())
 count=0
 for t in ls(b,'via'):
  xy=g(t,'at')
  if xy[2]==109.9 and xy[1] in (105.3,114.3):
   assert g(t,"net")[1]=="/GND"
   xy[1:]=[104.6 if xy[1]==105.3 else 115.35,109.5]
  if xy[1] in (110,111) and xy[2] in (88.7,89.6):
   assert g(t,'net')[1]=='/GND'
   x=109.35 if xy[1]==110 else 111.65
   y=88.60 if xy[2]==88.7 else 89.95
   xy[1:]=[x,y]; count+=1
   end=109.95 if x<110 else 111.05
   b.append(sp.loads(f'(segment (start {x} {y}) (end {end} {y}) (width 0.45) (layer "B.Cu") (net "/GND") (uuid "{uuid.uuid4()}"))'))
 assert count==4
 change(a,True);change(m,False)
 lib.write_text(sp.dumps(m));f.write_text(sp.dumps(b))
