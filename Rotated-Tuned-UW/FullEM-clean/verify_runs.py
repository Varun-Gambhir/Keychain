"""Audit clean-model runs: convergence, hood state, lumped setup, BLE metrics.

Usage: python verify_runs.py [run-dir ...]
With no arguments, audits every directory containing s11.csv.
"""
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import numpy as np


def audit(p: Path):
    log = p.parent / (p.name + ".log")
    status = "no-log"
    if log.exists():
        txt = log.read_text(errors="ignore")
        m = re.search(
            r"end-criteria of (-?[\d.]+)dB reached after (\d+) timesteps", txt
        )
        if m:
            status = f"CONV {m.group(2)} steps {m.group(1)}dB"
        else:
            m = re.search(r"Time for (\d+) iterations", txt)
            if m:
                energies = re.findall(r"Energy: ~\S+ \(\s*(-?[\d.]+)dB\)", txt)
                en = f" {energies[-1]}dB" if energies else ""
                status = f"MAX {m.group(1)} steps{en}"
            else:
                status = "incomplete"
    hood = "?"
    geom = "none"
    lumped = ""
    logtxt = log.read_text(errors="ignore") if log.exists() else ""
    if "lumped" in logtxt:
        glines = [ln for ln in logtxt.splitlines() if ln.startswith("lumped ")]
        geom = "sheet" if any("width " in ln for ln in glines) else "line"
    xmlf = p / "model.xml"
    if xmlf.exists():
        try:
            root = ET.parse(xmlf).getroot()
            mats = [
                e.attrib.get("Name", "")
                for e in root.iter()
                if e.tag.split("}")[-1] == "Material"
            ]
            hood = "hood" if any("Hood" in m for m in mats) else "nohood"
            els = []
            for e in root.iter():
                if e.tag.split("}")[-1] != "LumpedElement":
                    continue
                nm = e.attrib.get("Name", "")
                if nm.startswith("port"):
                    continue
                v = e.attrib.get("C") or e.attrib.get("L") or e.attrib.get("R")
                els.append(f"{nm}={float(v):.3g}")
            lumped = ",".join(els)
            if not lumped:
                geom = "none"
        except Exception as exc:  # pragma: no cover
            hood = f"xmlerr:{exc}"
    d = np.genfromtxt(p / "s11.csv", delimiter=",", names=True)
    f = d["MHz"]
    z = d["R_ohm"] + 1j * d["X_ohm"]
    ref = 35.0 if "U" in p.name else 50.0
    db = 20 * np.log10(np.abs((z - ref) / (z + ref)))
    band = (f >= 2402) & (f <= 2480)
    m2000 = (f >= 2000) & (f <= 2799)
    bi = np.flatnonzero(band)
    wi = bi[np.argmax(db[bi])]
    di = np.flatnonzero(m2000)[np.argmin(db[m2000])]
    i2440 = int(np.argmin(np.abs(f - 2440)))
    return {
        "status": status,
        "hood": hood,
        "geom": geom,
        "lumped": lumped,
        "dip": (f[di], db[di]),
        "worst": (f[wi], db[wi]),
        "z2440": z[i2440],
        "ref": ref,
        "db": db,
        "f": f,
    }


def main():
    dirs = [Path(a) for a in sys.argv[1:]]
    if not dirs:
        dirs = sorted(q.parent for q in Path(".").glob("*/s11.csv"))
    for p in dirs:
        if not (p / "s11.csv").exists():
            print(f"{p.name:42s} MISSING s11.csv")
            continue
        a = audit(p)
        print(
            f"{p.name:42s} {a['hood']:6s} {a['geom']:5s} {a['status']:24s} "
            f"{a['ref']:.0f}ohm dip {a['dip'][0]:4.0f} {a['dip'][1]:6.1f} "
            f"worst {a['worst'][1]:6.2f}@{a['worst'][0]:.0f} "
            f"Z2440 {a['z2440'].real:6.1f}{a['z2440'].imag:+6.1f}j "
            f"[{a['lumped']}]"
        )


if __name__ == "__main__":
    main()
