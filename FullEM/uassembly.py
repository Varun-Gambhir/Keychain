from pathlib import Path as P
import cadquery as c,subprocess
u=P('../RevU')
s=(u/'Keychain.kicad_pcb').read_text().replace('LP502020.step','APL502030.step').replace('Insulator-N.step','PlateW.step').replace('-16.2 9.25 -','-16.2 7.5 -')
for n in ['APL502030','PlateW']:s=s.replace('${KIPRJMOD}/models/'+n+'.step',str(P('../RevW/models/'+n+'.step').resolve()))
p=P('tempU.kicad_pcb');p.write_text(s.replace('${KIPRJMOD}',str(u.resolve())))
subprocess.run(['kicad-cli','pcb','export','step','--force','--user-origin','99.3x70mm','-o','tempU.step',str(p)],check=True)
c.Compound.makeCompound([c.importers.importStep(str(n)).val() for n in ['tempU.step',u/'Button-N.step']]).exportStep('RevU-APL502030.step')
for f in [p,P('tempU.step')]:f.unlink()
