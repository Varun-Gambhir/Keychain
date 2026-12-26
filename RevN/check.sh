set -e
K=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
python3 design.py
$K pcb drc --refill-zones --save-board Keychain.kicad_pcb -o drc.txt
$K sch erc Keychain.kicad_sch -o erc.txt
$K sch export pdf Keychain.kicad_sch -o Keychain-schematic.pdf
$K pcb export step --user-origin 99.3x70mm --force -o Keychain-assembly.step Keychain.kicad_pcb > /tmp/nstep
