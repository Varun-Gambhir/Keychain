"""Calibrated ideal-pi model for the W matching network.

The bare-board full-EM runs give the antenna impedance at the feed reference.
A converged matched run is used to fit ONE set of effective pi values
(C13, L2, C14) that absorbs the distributed pad/feed geometry.  Changes in the
nominal BOM values are then applied one-to-one to those effective values (fixed
offset model), because the parasitic copper is unchanged.

This is still a screening model: validate the selected BOM with a converged
full-EM run.
"""
import argparse
from pathlib import Path

import numpy as np
from scipy.optimize import differential_evolution, least_squares


def load_z(run, grid=None):
    d = np.genfromtxt(Path(run) / "s11.csv", delimiter=",", names=True)
    f = d["MHz"]
    z = d["R_ohm"] + 1j * d["X_ohm"]
    if grid is None:
        return f, z
    return np.interp(grid, f, z.real) + 1j * np.interp(grid, f, z.imag)


def pi_z(f, za, c13, l2, c14):
    """C13 shunt at feed, L2 series, C14 shunt at antenna; pF/nH/pF."""
    w = 2 * np.pi * f * 1e6
    c13 = np.asarray(c13) * 1e-12
    l2 = np.asarray(l2) * 1e-9
    c14 = np.asarray(c14) * 1e-12
    return 1 / (1j * w * c13 + 1 / (1j * w * l2 + 1 / (1 / za + 1j * w * c14)))


def fit_effective(bare_run, matched_run, nominal=(1.2, 3.0, 1.5)):
    grid = np.arange(2200.0, 2701.0, 10.0)
    za = load_z(bare_run, grid)
    zm = load_z(matched_run, grid)

    def resid(p):
        e = (pi_z(grid, za, *p) - zm) / (np.abs(zm) + 1.0)
        return np.r_[e.real, e.imag]

    r = least_squares(resid, nominal, bounds=(0, [10, 15, 10]))
    rms = float(np.sqrt(np.mean(r.fun ** 2)))
    return r.x, rms


def worst_db(f, za, c13, l2, c14, ref=50.0):
    z = pi_z(f, za, c13, l2, c14)
    db = 20 * np.log10(np.abs((z - ref) / (z + ref)))
    band = (f >= 2402) & (f <= 2480)
    return float(db[band].max())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--z2-bare", default="W1.2hood-bare-z2long")
    ap.add_argument("--z3-bare", default="W1.2hood-clean100-zref3-long")
    ap.add_argument("--matched", default="W-M1hood-sheet-z2long")
    ap.add_argument("--nominal", default="1.2,3.0,1.5")
    ap.add_argument("--tol", default="0.05,0.1,0.05",
                    help="absolute tolerances pF, nH, pF")
    args = ap.parse_args()
    nominal = np.array([float(v) for v in args.nominal.split(",")])
    tol = np.array([float(v) for v in args.tol.split(",")])

    eff, rms = fit_effective(args.z2_bare, args.matched, nominal)
    off = eff - nominal
    print(f"effective at nominal {nominal}: {np.round(eff, 3)}  rel-rms {rms:.3f}")
    print(f"offset nominal->effective: {np.round(off, 3)}")

    meshes = {}
    for tag, run in (("z2", args.z2_bare), ("z3", args.z3_bare)):
        f, z = load_z(run)
        m = (f >= 2300) & (f <= 2600)
        meshes[tag] = (f[m], z[m])

    print("converged matched check:", end=" ")
    for tag, (f, za) in meshes.items():
        print(f"{tag} {worst_db(f, za, *eff):.2f} dB", end="  ")
    print()

    def score(x, corners):
        if not corners:
            facs = [(0, 0, 0)]
        else:
            facs = [(a, b, c) for a in (-tol[0], tol[0])
                    for b in (-tol[1], tol[1])
                    for c in (-tol[2], tol[2])]
        worst = -99.0
        for f, za in meshes.values():
            for d in facs:
                w = np.asarray(x) + np.asarray(d) + off
                worst = max(worst, worst_db(f, za, *w))
        return worst

    for label, corners in (("nominal", False), ("abs-tol", True)):
        res = differential_evolution(
            score, [(0.1, 8), (0.1, 10), (0.1, 8)], seed=1, tol=1e-5,
            popsize=25, maxiter=400, polish=True, args=(corners,))
        print(f"both-mesh {label:7s}: C13={res.x[0]:.3f} pF "
              f"L2={res.x[1]:.3f} nH C14={res.x[2]:.3f} pF "
              f"worst={res.fun:.2f} dB")
    print(f"tolerances used: +/- {tol[0]} pF, {tol[1]} nH, {tol[2]} pF")


if __name__ == "__main__":
    main()
