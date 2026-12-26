"""U-branch matching analysis from full-EM impedance.

Two modes:
  python analyze_u.py --bare U-bare-bridge-hood-sheet-z2long
      Treats the run's feed impedance as Zant and predicts all buildable
      stock combinations (C13/C14 in {open, 1.5 pF}, L2 in {0, 2.4 nH}).
  python analyze_u.py --matched U-stock-C13C14-L2-hood-sheet-z2long \
      --c13 1.5 --l2 2.4 --c14 1.5
      De-embeds Zant from a matched run using the known U pi topology and
      either nominal or calibrated effective component values, then predicts
      the stock combinations.

Reference for scoring is 35 ohm (U convention), over 2402-2480 MHz.
"""
import argparse

import numpy as np


def load_z(run):
    d = np.genfromtxt(run + "/s11.csv", delimiter=",", names=True)
    return d["MHz"], d["R_ohm"] + 1j * d["X_ohm"]


def pi_z(f, za, c13_pf, l2_nh, c14_pf):
    w = 2 * np.pi * f * 1e6
    y = 1 / za + 1j * w * c14_pf * 1e-12
    z_ant = 1 / y
    z_series = z_ant + 1j * w * l2_nh * 1e-9
    y_in = 1 / z_series + 1j * w * c13_pf * 1e-12
    return 1 / y_in


def deembed(f, zin, c13_pf, l2_nh, c14_pf):
    w = 2 * np.pi * f * 1e6
    y_no_c13 = 1 / zin - 1j * w * c13_pf * 1e-12
    z_after_l2 = 1 / y_no_c13
    z_ant_par_c14 = z_after_l2 - 1j * w * l2_nh * 1e-9
    return 1 / (1 / z_ant_par_c14 - 1j * w * c14_pf * 1e-12)


def worst_db(f, z, ref=35.0):
    db = 20 * np.log10(np.abs((z - ref) / (z + ref)))
    band = (f >= 2402) & (f <= 2480)
    return float(db[band].max())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bare")
    ap.add_argument("--matched")
    ap.add_argument("--c13", type=float, default=1.5)
    ap.add_argument("--l2", type=float, default=2.4)
    ap.add_argument("--c14", type=float, default=1.5)
    ap.add_argument("--off", action="store_true",
                    help="apply W-calibrated offsets (+0.324, +0.482, -0.219)")
    args = ap.parse_args()
    if args.bare:
        f_all, z_all = load_z(args.bare)
        label = f"bare {args.bare}"
    else:
        f_all, zin = load_z(args.matched)
        c13, l2, c14 = args.c13, args.l2, args.c14
        if args.off:
            c13 += 0.324
            l2 += 0.482
            c14 -= 0.219
        z_all = deembed(f_all, zin, c13, l2, c14)
        label = (f"de-embedded from {args.matched} "
                 f"(eff {c13:.2f} pF, {l2:.2f} nH, {c14:.2f} pF)")
    m = (f_all >= 2300) & (f_all <= 2600)
    f = f_all[m]
    za = z_all[m]
    i2440 = int(np.argmin(abs(f - 2440)))
    print(label, "Zant2440 =", np.round(za[i2440], 2))
    # offsets only applied to populated parts in the stock sweep
    for l2 in (0.0, 2.4):
        for c13 in (0.0, 1.5):
            for c14 in (0.0, 1.5):
                ce = c13 + (0.324 if (args.off and c13) else 0)
                le = l2 + ((0.482 if l2 else 0) if args.off else 0)
                cc = c14 + (-0.219 if (args.off and c14) else 0)
                if l2 == 0:
                    w = 2 * np.pi * f * 1e6
                    # copper bridge: both shunt caps add at nearly one node
                    z = 1 / (1 / za + 1j * w * (ce + cc) * 1e-12)
                else:
                    z = pi_z(f, za, ce, le, cc)
                wst = worst_db(f, z)
                zi = z[i2440]
                print(f"L2={l2:3.1f} C13={c13:3.1f} C14={c14:3.1f} "
                      f"worst {wst:6.2f} dB  Z2440 {zi.real:6.1f}{zi.imag:+6.1f}j")


if __name__ == "__main__":
    main()
