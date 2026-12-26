set -e
/tmp/ch59/bin/python build.py
K=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
$K pcb drc --schematic-parity --refill-zones --save-board Keychain.kicad_pcb -o drc.txt
$K sch erc Keychain.kicad_sch -o erc.txt
