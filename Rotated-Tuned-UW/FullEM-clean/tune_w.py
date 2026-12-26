"""Local finite-difference surrogate for W matching BOM from EM pilots.

Fits a first-order model in log(C13), log(L2), log(C14) to complex Z(f) using
one baseline run plus three one-at-a-time perturbation runs, then optimises
worst BLE reflection (50 ohm) with differential evolution.

This is a screening aid only: any candidate must be confirmed with a converged
full-EM run.
"""
import argparse
from pathlib import Path

import numpy as np
from scipy.optimize import differential_evolution

C = 1e-12
N = 1e-9
GRID = np.arange(2000.0, 2801.0, 1.0)


def load_z(run, grid=GRID):
    d = np.genfromtxt(Path(run) / "s11.csv", delimiter=",", names=True)
    f = d["MHz"]
    z = d["R_ohm"] + 1j * d["X_ohm"]
    return np.interp(grid, f, z.real) + 1j * np.interp(grid, f, z.imag)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-run", default="W-M1hood-sheet-z2long")
    ap.add_argument("--base", default="1.2,3.0,1.5", help="C13 pF, L2 nH, C14 pF")
    ap.add_argument("--c13-run", default="W-C13hi-hood-sheet-z2pilot")
    ap.add_argument("--c13-val", default="2.0,3.0,1.5")
    ap.add_argument("--l2-run", default="W-L2hi-hood-sheet-z2pilot")
    ap.add_argument("--l2-val", default="1.2,3.6,1.5")
    ap.add_argument("--c14-run", default="W-C14hi-hood-sheet-z2pilot")
    ap.add_argument("--c14-val", default="1.2,3.0,2.3")
    ap.add_argument("--ref", type=float, default=50.0)
    args = ap.parse_args()

    def pv(s):
        a, b, c = [float(v) for v in s.split(",")]
        return np.array([a * C, b * N, c * C])

    p0 = pv(args.base)
    runs = [(args.c13_run, pv(args.c13_val)),
            (args.l2_run, pv(args.l2_val)),
            (args.c14_run, pv(args.c14_val))]
    z0 = load_z(args.base_run)
    dz = np.zeros((3, len(GRID)), dtype=complex)
    for j, (run, pj) in enumerate(runs):
        zj = load_z(run)
        # one-at-a-time difference; identify changed parameter
        k = int(np.argmax(np.abs(pj - p0) / p0))
        assert abs(pj[(k + 1) % 3] - p0[(k + 1) % 3]) < 1e-15
        assert abs(pj[(k + 2) % 3] - p0[(k + 2) % 3]) < 1e-15
        dz[k] = (zj - z0) / np.log(pj[k] / p0[k])

    def predict(p):
        lp = np.log(np.asarray(p) / p0)
        return z0 + lp[0] * dz[0] + lp[1] * dz[1] + lp[2] * dz[2]

    def worst(p):
        z = predict(p)
        db = 20 * np.log10(np.abs((z - args.ref) / (z + args.ref)))
        band = (GRID >= 2402) & (GRID <= 2480)
        return db[band].max()

    bounds_p = [(0.05 * C, 10 * C), (0.2 * N, 15 * N), (0.05 * C, 10 * C)]
    res = differential_evolution(worst, bounds_p, seed=2, tol=1e-5,
                                 popsize=30, maxiter=800, polish=True)
    c13, l2, c14 = res.x
    print(f"surrogate BLE worst {res.fun:.2f} dB @ 50 ohm")
    print(f"  C13={c13 / C:.3f} pF  L2={l2 / N:.3f} nH  C14={c14 / C:.3f} pF")
    z = predict(res.x)
    for fr in (2402, 2440, 2480):
        i = int(np.argmin(np.abs(GRID - fr)))
        db = 20 * np.log10(abs((z[i] - args.ref) / (z[i] + args.ref)))
        print(f"  {fr}: Z={z[i].real:.1f}{z[i].imag:+.1f}j S={db:.2f} dB")


if __name__ == "__main__":
    main()
