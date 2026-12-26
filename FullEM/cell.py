import cadquery as c
from pathlib import Path
p=Path('../RevW')
for name,w,l,h in [('APL502030',30,20,5),('PlateW',30.5,20.5,.3)]:
 c.Workplane('XY').box(w,l,h,centered=(True,True,False)).val().exportStep(str(p/'models'/(name+'.step')))
for f in [*p.glob('Keychain.kicad_*'),p/'RevW-BOM.csv']:
 s=f.read_text().replace('20x20x5','APL502030 20x30x5').replace('LP502020.step','APL502030.step').replace('Insulator-N.step','PlateW.step').replace('-15 9.25 -','-16.2 7.5 -').replace('XL7EL89CKI-111YLC-32M','YSX321SL 32MHz 12pF').replace('2016-4Pin_2.0x1.6mm','3225-4Pin_3.2x2.5mm')
 f.write_text(s)
