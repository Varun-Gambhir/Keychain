set -e
K=/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli
$K pcb export gerbers -l F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts -o Gerbers-RevW/ Keychain.kicad_pcb
$K pcb export drill --excellon-units mm --excellon-separate-th -o Gerbers-RevW/ Keychain.kicad_pcb
zip -qj Keychain-RevW-Gerbers.zip Gerbers-RevW/*
$K pcb export gerbers -l B.Paste,F.Paste,Edge.Cuts -o Stencil-RevW/ Keychain.kicad_pcb
python3 stencil.py
for a in bottom:rear top:board right:side front:stack; do $K pcb render --side ${a%:*} --width 1600 --height 1400 -o Keychain-${a#*:}.png Keychain.kicad_pcb >/tmp/rendV; done
