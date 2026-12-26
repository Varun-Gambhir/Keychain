set -e
python update.py
python battery.py
for v in U W;do (cd Rev$v
kicad-cli pcb drc --schematic-parity --refill-zones --save-board --all-track-errors -o drc.txt Keychain.kicad_pcb
head -15 drc.txt
kicad-cli sch erc -o erc.txt Keychain.kicad_sch
kicad-cli pcb export gerbers -l F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts -o ../Panel/$v/ Keychain.kicad_pcb >/dev/null
kicad-cli pcb export drill --excellon-units mm --excellon-separate-th -o ../Panel/$v/ Keychain.kicad_pcb >/dev/null
);done
