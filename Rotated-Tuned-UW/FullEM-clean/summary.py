"""Summarise clean-model s11.csv runs for U and W.

Usage: python summary.py [run-dir ...]
With no arguments, summarises every directory containing s11.csv.
Reports the 50 ohm and board-reference dips, BLE worst point and edge values.
"""
import sys
from pathlib import Path

import numpy as np


def metrics(path):
    d = np.genfromtxt(path / "s11.csv", delimiter=",", names=True)
    f = d["MHz"]
    z = d["R_ohm"] + 1j * d["X_ohm"]
    out = {}
    for ref in (50.0, 35.0):
        db = 20 * np.log10(np.abs((z - ref) / (z + ref)))
        m = (f >= 2000) & (f <= 2799)
        j = np.flatnonzero(m)[np.argmin(db[m])]
        b = (f >= 2402) & (f <= 2480)
        k = np.flatnonzero(b)[np.argmax(db[b])]
        out[ref] = (
            f[j], db[j], db[k], f[k], db[f == 2402][0], db[f == 2442][0], db[f == 2480][0],
            z[f == 2440][0],
        )
    return out


def main():
    if len(sys.argv) > 1:
        paths = [Path(p) for p in sys.argv[1:]]
    else:
        paths = sorted(p.parent for p in Path(".").glob("*/s11.csv"))
    for p in paths:
        if not (p / "s11.csv").exists():
            print(p, "MISSING")
            continue
        m = metrics(p)
        print(f"{p.name}")
        for ref, v in m.items():
            dip, depth, worst, at, e0, em, e1, z2440 = v
            print(
                f"  {ref:>2.0f}ohm dip {dip:6.0f} {depth:7.2f} dB  "
                f"worst {worst:6.2f} @{at:.0f}  "
                f"2402 {e0:6.2f} 2442 {em:6.2f} 2480 {e1:6.2f}  "
                f"Z2440 {z2440.real:6.1f}{z2440.imag:+6.1f}j"
            )


if __name__ == "__main__":
    main()
