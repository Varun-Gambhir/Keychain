set -e
kicad-cli pcb drc -o drc.txt Robu-UW.kicad_pcb
kicad-cli pcb export gerbers -l F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts,User.1 -o fab/ Robu-UW.kicad_pcb
kicad-cli pcb export drill --excellon-units mm --excellon-separate-th -o fab/ Robu-UW.kicad_pcb
