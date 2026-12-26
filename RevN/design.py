from pathlib import Path as P
import re
part='TSC017A07026A'
for file in ['Keychain.kicad_sch','Keychain.kicad_sym','Keychain.kicad_pcb','RevM-BOM.csv','RevM-Full-BOM.csv','RevM-placement.csv']:
 s=P('../RevM/'+file).read_text().replace('B3U-3000P',part).replace('B3U',part).replace('REV M','REV N').replace('Rev M','Rev N')
 if file.endswith(('sch','sym')):
  i=s.index('(symbol "SW1_1_1"')
  j=s.index('(pin passive',i)
  s=s[:j]+'(pin passive line(at 0 -7.62 90)(length 5.08)(name "CASE" (effects(font(size 1 1))))(number "3" (effects(font(size 1 1)))))'+s[j:]
  s=s.replace('(pin "1" (uuid 93ccd061','(pin "3" (uuid 185be657-7772-49de-a36f-1a79f5aa0428))(pin "1" (uuid 93ccd061').replace('(symbol(lib_id "Keychain:SW1")','(label "GND"(at 441.96 111.76 270)(effects(font(size 1.27 1.27))(justify left bottom)))(symbol(lib_id "Keychain:SW1")')
 if file.endswith('pcb'):
  i=s.index('(footprint "Keychain:'+part)
  j=s.index('\n\t)',i)
  head=s[i:s.index('(attr smd)',i)].replace('134.05 85.45 90','130.85 85.45')
  def body(lib):
   b='(attr through_hole)'
   for a,c,d,e,l in [(0,-2.25,2.75,2.25,'Fab'),(2.75,-1.2,7,1.2,'Fab'),(-.2,-2.45,7.2,2.45,'CrtYd')]:
    b+=f'(fp_rect(start {a} {c})(end {d} {e})(stroke(width 0.05)(type solid))(fill none)(layer "B.{l}"))'
   for n,x,y,net in [(1,.775,1.5,'GND'),(2,.775,-1.5,'KEY'),(3,2.625,0,'GND')]:
    k='' if lib else f'(net "/{net}")'
    b+=f'(pad "{n}" thru_hole circle(at {x} {y})(size 1.65 1.65)(drill 1)(layers "*.Cu" "*.Mask"){k})'
   return b+'(model "${KIPRJMOD}/models/'+part+'.step"(offset(xyz 0 0 0))(scale(xyz 1 1 1))(rotate(xyz 0 0 0)))'
  P('Keychain.pretty/'+part+'.kicad_mod').write_text(f'(footprint "{part}"(version 20241229)(generator pcbnew)(layer "F.Cu")'+body(True).replace('B.','F.').replace('.775 1.5','.775 TEMP').replace('.775 -1.5','.775 1.5').replace('.775 TEMP','.775 -1.5')+')')
  s=s[:i]+head+body(False)+s[j:]
  s=s.replace('Insulator-J','Insulator-N').replace('131 83.45','129.25 83.45').replace('131 88)','129.25 88)').replace('131 85.46)','129.25 85.46)').replace('134.05 83.2)','131.625 80.775)').replace('134.05 83.75)','131.625 83.95)')
 s=s.replace('Omron '+part+',Side-actuated SMT without boss','BZCN '+part+',Right angle through hole 7 mm grounded tab').replace('34.75,15.45,90,GND KEY','31.55,15.45,0,GND KEY GND').replace('31.7,18,0','29.95,18,0').replace('131.000000,-88.000000','129.250000,-88.000000').replace('134.050000,-85.450000,90.000000','130.850000,-85.450000,0.000000')
 P(file.replace('RevM','RevN')).write_text(s)
