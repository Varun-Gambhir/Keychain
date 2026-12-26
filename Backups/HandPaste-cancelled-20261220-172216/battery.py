from pathlib import Path
for f in [Path('RevU/Keychain.kicad_'+k) for k in ['pcb','sch','sym']]+[Path('RevU/RevU-BOM.csv')]:
 s=f.read_text().replace('20x20x5','APL502030 20x30x5').replace('LP502020.step','APL502030.step').replace('Insulator-N.step','PlateW.step').replace('-16.2 9.25 -','-16.2 7.5 -').replace('26 x 21.6 x 0.30','20.5 x 30.5 x 0.30').replace('Protected 1S 20 × 20 × 5 mm LiPo • confirm current rating','APL502030 450 mAh 20 × 30 × 5 mm • verify protection and ratings')
 f.write_text(s)
