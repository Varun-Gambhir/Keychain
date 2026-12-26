from pathlib import Path
import re
s=Path('../RevP/Keychain.kicad_pcb').read_text()
assert s.count('(at 110 107.6 180)')==1
s=s.replace('(at 110 107.6 180)','(at 110 108.6 180)').replace('"REV P"','"REV Q"')
assert len(re.findall(r'\(start [\d.]+ 104\.52\)',s))==4
s=re.sub(r'(\(start [\d.]+ )104\.52\)',r'\g<1>105.52)',s)
Path('Keychain.kicad_pcb').write_text(s)
