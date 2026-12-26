K=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
$K pcb drc --schematic-parity --refill-zones --save-board Keychain.kicad_pcb -o drc.txt
$K sch erc Keychain.kicad_sch -o erc.txt
$K pcb export step --user-origin 99.3x70mm --force -o Keychain-assembly.step Keychain.kicad_pcb >/tmp/pstepW
$K sch export pdf -o Keychain-schematic.pdf Keychain.kicad_sch
$K pcb export pos --format csv --units mm -o RevW-placement.csv Keychain.kicad_pcb
