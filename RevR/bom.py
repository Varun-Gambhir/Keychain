from look import *
import csv
board=loads(P('Keychain.kicad_pcb').read_text())
refs={p[2]:a for a in ls(board,'footprint') for p in ls(a,'property') if p[1]=='Reference'}
with open('RevR-BOM.csv','w') as out:
 w=csv.writer(out)
 w.writerow(['Reference','Value','Footprint','STEP X mm','STEP Y mm','KiCad angle','Side','Pin assignments'])
 for r,a in sorted(refs.items()):
  x,y,*rot=g(a,'at')[1:]
  w.writerow([r,ls(a,'property')[1][2],a[1].split(':')[-1],round(x-99.3,5),round(70-y,5),(rot or [0])[0],val(a,'layer'),' '.join(p[1]+'='+val(p,'net').strip('/') for p in ls(a,'pad') if p[1])])
seen=[]
with open('RevR-Full-BOM.csv','w') as out:
 w=csv.writer(out)
 for row in csv.reader(open('../RevQ/RevQ-Full-BOM.csv')):
  qty,r,n,desc,note=row
  if r in ['C7 C8','L1','L3']:continue
  if r=='U4':n,desc,note='WCH CH592F','QFN28 4x4 mm 0.4 mm pitch 2.7 mm EP','LDO mode only. Ground pin 0'
  if r=='R11':note='PA4 active-low wake'
  if r=='Y1':n,note='32 MHz crystal','Verify internal capacitance trim and oscillator startup'
  if r=='R7 R8 R9 R10':qty,r,note=2,'R9 R10','Software I2C pull-ups'
  if r=='C1 C2 C3 C4 C6 C16':qty,r=5,'C1 C2 C3 C4 C6'
  if r.startswith('C5 '):
   w.writerow([1,'C9','470 nF','0402 X5R/X7R','VINTA bypass']);seen.append('C9')
   qty,r=3,'C5 C10 C18'
  if r=='C12 C17':r='C11 C12'
  if r=='C13 C14':qty,n,note=0,'DNP','Optional shunt matching positions. Leave both open'
  if r=='L2':n,desc,note='0 ohm jumper','0201 resistor','Fit for direct feed. Tune on hardware'
  if r=='PCB':n='Rev R carrier'
  if r.startswith('TP1 '):desc='RST GND SCL GND'
  if r=='J3':note='GND TX RX PB22. Leave empty after programming'
  w.writerow([qty,r,n,desc,note]);seen.extend(r.split())
assert not set(refs)-set(seen),set(refs)-set(seen)
print(len(refs),'footprints')
