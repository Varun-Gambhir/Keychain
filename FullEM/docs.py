from pathlib import Path
import re
w=Path('../RevW')
def fix(t):
 return t.replace('26 x 21.6 x 0.30','20.5 x 30.5 x 0.30').replace('Protected 1S 20 × 20 × 5 mm LiPo • confirm current rating','APL502030 450 mAh 20 × 30 × 5 mm • verify protection and ratings').replace('RUN 2-pin posts + shorting shunt','RUN link • short wire or header with shunt')
for f in [w/'RevW-BOM.csv',Path('../Keychain-5U-5V.csv')]:
 t=fix(f.read_text())
 if '5U' in f.name:
  t=t.replace('V refs','W refs').replace('5V,Needed','5W,Needed').replace('XL7EL89CKI-111YLC-32M,Crystal_SMD_2016-4Pin_2.0x1.6mm,Y1,Y1,5,5,10,,','XL7EL89CKI-111YLC-32M,Crystal_SMD_2016-4Pin_2.0x1.6mm,Y1,,5,0,5,6,1\nYSX321SL 32 MHz 12 pF,Crystal_SMD_3225-4Pin_3.2x2.5mm,,Y1,0,5,5,6 planned,1 planned')
  f=Path('../Keychain-5U-5W.csv')
 f.write_text(t)
f=w/'README.md'
t=f.read_text().replace('The 20 × 20 × 5 mm model specifies size only.', 'The APL502030 model is a 20 × 30 × 5 mm rectangular envelope for the reported 450 mAh cell. Allow additional space for tabs, leads and protection hardware.').replace('JP1 links REG to 3V3.', 'JP1 links REG to 3V3. Keep it closed during normal use. A soldered insulated wire can replace the modeled low header and shunt. Leave J3 empty after programming.').replace('0.30 mm insulating','20.5 × 30.5 × 0.30 mm insulating')
t=re.sub('The 8 pF crystal.*','Y1 uses a 32 MHz YSX321SL, 3225, CL 12 pF. Use the internal load bank. Trial settings of 20 and 22 pF per pin assume 1–2 pF total stray load. Measure startup and frequency error across voltage and temperature before committing a trim value.',t)
t=re.sub('https://xonstorage[^)]+','https://www.yangxing.hk/products-detail/ysx321sl',t)
f.write_text(t)
