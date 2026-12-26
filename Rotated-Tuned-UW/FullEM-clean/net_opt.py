"""Fit a C13-L2-C14 matching network to an EM-extracted antenna impedance.

The input CSV is either:
  * a bare antenna / copper-link run (Z is the antenna load, no series L2), or
  * an L2-only run (use --minus-l2 to remove the known series inductance).

The network topology is the board's:
    port --+-- C13 -- GND
           |
          L2
           |
           +-- C14 -- GND
           |
        Z_antenna

Optimises component values for the worst reflection over the BLE band
(2402..2480 MHz) and reports nominal plus tolerance sensitivity.
"""
import argparse
from pathlib import Path

import numpy as np
from scipy.optimize import differential_evolution


def load_z(path, minus_l2=0.0, fmin=2000.0, fmax=2800.0):
    d = np.genfromtxt(path, delimiter=",", names=True)
    f = d["MHz"]
    z = d["R_ohm"] + 1j * d["X_ohm"]
    m = (f >= fmin) & (f <= fmax)
    f = f[m]
    z = z[m]
    if minus_l2:
        z = z - 1j * 2 * np.pi * f * 1e6 * minus_l2
    return f, z


def zin(f, za, c13, l2, c14):
    w = 2 * np.pi * f * 1e6
    y = 1 / za + 1j * w * c14
    z = 1j * w * l2 + 1 / y
    return 1 / (1 / z + 1j * w * c13)


def metrics(f, zr, ref):
    db = 20 * np.log10(np.abs((zr - ref) / (zr + ref)))
    ble = (f >= 2402) & (f <= 2480)
    i = np.flatnonzero(ble)[np.argmax(db[ble])]
    j = np.argmin(db)
    return db[i], f[i], db[j], f[j], db


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("csv")
    ap.add_argument("--ref", type=float, default=35.0)
    ap.add_argument("--minus-l2", type=float, default=0.0, help="henries")
    ap.add_argument("--bounds", default="0,10,0,10,0,10",
                    help="c13pF,l2nH,c14pF lower/upper")
    ap.add_argument("--tol-pct", type=float, default=0.0,
                    help="if >0 optimise worst corner over +/- tol on C and L")
    ap.add_argument("--seed", type=int, default=1)
    args = ap.parse_args()
    f, za = load_z(args.csv, args.minus_l2)
    lo = [float(v) for v in args.bounds.split(",")]
    bounds = [(lo[0], lo[1]), (lo[2], lo[3]), (lo[4], lo[5])]
    ref = args.ref

    def score(x, robust=False):
        if not robust:
            zr = zin(f, za, x[0] * 1e-12, x[1] * 1e-9, x[2] * 1e-12)
            return metrics(f, zr, ref)[0]
        worst = -1e9
        frac = args.tol_pct / 100.0
        for sc13 in (-1, 0, 1):
            for sl2 in (-1, 0, 1):
                for sc14 in (-1, 0, 1):
                    zr = zin(f, za,
                             x[0] * (1 + sc13 * frac) * 1e-12,
                             x[1] * (1 + sl2 * frac) * 1e-9,
                             x[2] * (1 + sc14 * frac) * 1e-12)
                    worst = max(worst, metrics(f, zr, ref)[0])
        return worst

    robust = args.tol_pct > 0
    res = differential_evolution(
        lambda x: score(x, robust), bounds, seed=args.seed,
        tol=1e-4, popsize=25, maxiter=500, polish=True,
    )
    c13, l2, c14 = res.x
    zr = zin(f, za, c13 * 1e-12, l2 * 1e-9, c14 * 1e-12)
    worst, wat, dip, dipf, db = metrics(f, zr, ref)
    print(f"{args.csv} ref={ref:g} minusL2={args.minus_l2}"
          + (f" tol=+/-{args.tol_pct:g}%" if robust else ""))
    print(f"  C13={c13:.4f} pF  L2={l2:.4f} nH  C14={c14:.4f} pF")
    print(f"  worst BLE {worst:.2f} dB @ {wat:.0f} MHz  "
          f"dip {dipf:.0f} MHz {dip:.2f} dB")
    for fr in (2402, 2442, 2480):
        i = np.argmin(np.abs(f - fr))
        print(f"    {fr} MHz Z={zr[i].real:.1f}{zr[i].imag:+.1f}j "
              f"S11={db[i]:.2f} dB")
    if not robust:
        for pct in (-5, -2, 0, 2, 5):
            x = np.array([c13, l2, c14]) * (1 + pct / 100)
            zt = zin(f, za, x[0] * 1e-12, x[1] * 1e-9, x[2] * 1e-12)
            w, wa, d, df, _ = metrics(f, zt, ref)
            print(f"  all {pct:+d}%: worst {w:.2f} @{wa:.0f} dip {df:.0f} {d:.2f}")


if __name__ == "__main__":
    main()
