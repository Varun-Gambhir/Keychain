"""Export metrics table for selected runs to CSV.

Usage: python export_results.py OUT.csv run1 run2 ...
"""
import csv
import sys
from pathlib import Path

from verify_runs import audit


def main():
    out = Path(sys.argv[1])
    runs = sys.argv[2:]
    rows = []
    for run in runs:
        p = Path(run)
        if not (p / "s11.csv").exists():
            continue
        a = audit(p)
        z = a["z2440"]
        db = a["db"]
        f = a["f"]
        idx = {fr: int(abs(f - fr).argmin()) for fr in (2402, 2442, 2480)}
        rows.append({
            "run": p.name,
            "hood": a["hood"],
            "convergence": a["status"],
            "lumped": a["lumped"],
            "ref_ohm": a["ref"],
            "dip_MHz": round(float(a["dip"][0])),
            "dip_dB": round(float(a["dip"][1]), 3),
            "worst_BLE_dB": round(float(a["worst"][1]), 3),
            "worst_MHz": round(float(a["worst"][0])),
            "2402_dB": round(float(db[idx[2402]]), 3),
            "2442_dB": round(float(db[idx[2442]]), 3),
            "2480_dB": round(float(db[idx[2480]]), 3),
            "R2440_ohm": round(float(z.real), 2),
            "X2440_ohm": round(float(z.imag), 2),
        })
    with out.open("w", newline="") as fp:
        w = csv.DictWriter(fp, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("wrote", out, len(rows), "rows")


if __name__ == "__main__":
    main()
