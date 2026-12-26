set -e
python panel.py
kicad-cli pcb drc --all-track-errors -o drc.txt UW4.kicad_pcb
head -10 drc.txt
kicad-cli pcb export gerbers --use-drill-file-origin -l F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts,User.1 -o positive/ UW4.kicad_pcb >/dev/null
kicad-cli pcb export drill --drill-origin plot --excellon-units mm --excellon-separate-th -o positive/ UW4.kicad_pcb
python - <<'PY'
from pathlib import Path
import re
for p in Path('positive').glob('*.drl'):
 p.write_text(re.sub(r'([XY])([\d.]+)',lambda m:m[1]+format(float(m[2]),'.3f'),p.read_text()))
PY
../../../../KiCad/openEMS/env/bin/python -Wignore poscheck.py |tee verification.txt
