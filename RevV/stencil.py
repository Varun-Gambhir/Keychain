"""After KiCad plot, omit the four C13 / C14 tuning pad flashes from the prototype stencil."""
from pathlib import Path
p=Path('Stencil-RevV/Keychain-B_Paste.gbp')
data=p.read_text()
skip={'X107710000Y-87470000D03*','X107710000Y-86510000D03*','X104690000Y-87410000D03*','X104690000Y-86450000D03*'}
for flash in skip:
 assert data.count(flash+'\n')==1, 'Recheck DNP coordinates before exporting the stencil'
 data=data.replace(flash+'\n','')
p.write_text(data)
