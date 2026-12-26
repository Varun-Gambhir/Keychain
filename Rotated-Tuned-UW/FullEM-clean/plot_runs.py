"""Plot reflection curves for selected runs.

Usage: python plot_runs.py OUT.png --ref 50 "Label=run-dir" ...
"""
import argparse

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--ref", type=float, required=True)
ap.add_argument("--title", default="")
ap.add_argument("runs", nargs="+")
args = ap.parse_args()

fig, ax = plt.subplots(figsize=(9, 5), layout="constrained")
for spec in args.runs:
    label, run = spec.split("=", 1)
    d = np.genfromtxt(run + "/s11.csv", delimiter=",", names=True)
    f = d["MHz"]
    z = d["R_ohm"] + 1j * d["X_ohm"]
    db = 20 * np.log10(np.abs((z - args.ref) / (z + args.ref)))
    m = (f >= 2000) & (f <= 2700)
    ax.plot(f[m], db[m], lw=1.8, label=label)
ax.axvspan(2402, 2480, color="#51b694", alpha=0.13)
ax.axhline(-10, ls=":", color="#ba5014", lw=1)
ax.set_xlim(2100, 2650)
ax.set_ylim(-30, 0)
ax.set_xlabel("Frequency (MHz)")
ax.set_ylabel(f"Reflection vs {args.ref:g} ohm (dB)")
ax.grid(alpha=0.2)
if args.title:
    ax.set_title(args.title, loc="left", weight="bold")
ax.legend(fontsize=9, loc="lower left")
fig.savefig(args.out, dpi=160)
print("wrote", args.out)
