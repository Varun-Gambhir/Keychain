"""Combine trimmed Rev U (U-y330) and Rev W side by side with a 2.5 mm gap.

Output: one KiCad board containing two independent closed Edge.Cuts loops,
for a single Gerber/drill export using Robu's 'Different Design = 2' option.
No V-cut, mouse-bite or rail geometry is drawn.
"""
import uuid
from pathlib import Path

import sexpdata as sp

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = Path(__file__).resolve().parent
SRC = {
    "U": ROOT / "Rotated-Tuned-UW/FullEM-clean/candidates/U-y330.kicad_pcb",
    "W": ROOT / "Rotated-Tuned-UW/RevW/Keychain.kicad_pcb",
}
BOARD_WIDTH = 36.8
GAP = 2.5
DX = {"U": 0.0, "W": BOARD_WIDTH + GAP}
BOARD_ITEMS = {"footprint", "segment", "via", "zone",
               "gr_arc", "gr_line", "gr_circle", "gr_rect", "gr_text"}


def key(q):
    return str(q[0]) if isinstance(q, list) and q else ""


def get(a, k):
    return next(t for t in a if key(t) == k)


def visit(a, tag, dx):
    k = key(a)
    if k == "uuid":
        a[1] = str(uuid.uuid5(uuid.NAMESPACE_URL, tag + a[1]))
    if k == "net" and a[1]:
        a[1] = "/" + tag + "/" + a[1].lstrip("/")
    if k == "xy":
        a[1] = round(a[1] + dx, 6)
    for t in a:
        if isinstance(t, list):
            visit(t, tag, dx)


out = [sp.Symbol("kicad_pcb")]
for r in ("U", "W"):
    dx = DX[r]
    board = sp.loads(SRC[r].read_text())
    for a in board[1:]:
        k = key(a)
        if k not in BOARD_ITEMS:
            if r == "U":
                out.append(a)
            continue
        if k == "footprint":
            get(a, "property")[2] = r + "_" + get(a, "property")[2]
            a[:] = [i for i in a if key(i) != "path"]
        for t in a:
            if key(t) in ("at", "start", "end", "mid", "center"):
                t[1] = round(t[1] + dx, 6)
        visit(a, r, dx)
        out.append(a)

out_path = OUT_DIR / "Robu-UW-2Design.kicad_pcb"
out_path.write_text(sp.dumps(out))
print("wrote", out_path, "dx", DX, "total width", BOARD_WIDTH + GAP + BOARD_WIDTH)
