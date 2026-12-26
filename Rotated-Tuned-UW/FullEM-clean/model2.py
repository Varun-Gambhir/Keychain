"""Corrected full-board openEMS model.

Key differences from ../FullEM/model.py:
  * Copper is exported as 2-D zero-thickness PEC sheets made from merged
    simulation-grid cells (standard openEMS sheet modelling), not as a 1-D
    wire grid sampled only at grid nodes.  A 0.5 mm printed trace no longer
    collapses to a 0.2 mm wire.
  * The grid is locally refined over the RF/antenna area and graded out to
    the same 36 x 41 mm board domain, so a dense in-plane mesh does not cost
    millions of cells over the unused board area.
  * The antenna short overlap and W link keep-out are handled in exact
    geometry rather than a pitch-dependent dilation guard.
  * The port and ideal matching components are placed at fixed physical
    locations aligned to grid lines and inserted at their exact footprint
    pad centres.
"""
import argparse
import json
import platform
import sys
from pathlib import Path

import numpy as np

assert platform.machine() == "arm64"

from openEMS import openEMS
from CSXCAD import ContinuousStructure

import shapely as sh

from geom2 import copper_exact


def smooth_axis_lines(dense_lo, dense_hi, anchor, pitch, dom_lo, dom_hi,
                      ratio=1.45, max_step=2.0):
    """Uniform dense lines on [dense_lo,dense_hi] + graded outside."""
    k0 = int(np.ceil((dense_lo - anchor) / pitch - 1e-9))
    k1 = int(np.floor((dense_hi - anchor) / pitch + 1e-9))
    dense = anchor + np.arange(k0, k1 + 1) * pitch

    def expand(edge, end, sign):
        pts = []
        step = pitch * ratio
        pos = edge
        while True:
            nxt = pos + sign * step
            if (sign > 0 and nxt >= end - 0.7 * pitch) or (
                sign < 0 and nxt <= end + 0.7 * pitch
            ):
                break
            pts.append(nxt)
            pos = nxt
            step = min(step * ratio, max_step)
        pts.append(end)
        return pts

    left = expand(dense[0], dom_lo, -1)[:-1][::-1] if False else None
    left = sorted(expand(dense[0], dom_lo, -1)[:-1])
    right = expand(dense[-1], dom_hi, +1)[:-1]
    return np.concatenate([left, dense, right])


def mask_to_rect_boxes(mask, X, Y, level):
    """Merge True cells into vertically extended axis-aligned sheet boxes."""
    boxes = []
    active = {}
    nx, ny = mask.shape[1], mask.shape[0]
    for j in range(ny):
        row = mask[j]
        if not row.any():
            runs = []
        else:
            d = np.diff(np.r_[False, row, False].astype(np.int8))
            starts = np.flatnonzero(d == 1)
            stops = np.flatnonzero(d == -1)
            runs = [(int(a), int(b - 1)) for a, b in zip(starts, stops)]
        new_active = {}
        for key in runs:
            new_active[key] = active.get(key, j)
        for key, j0 in active.items():
            if key not in new_active:
                i0, i1 = key
                boxes.append((X[i0], Y[j0], X[i1 + 1], Y[j], level))
        active = new_active
    j = ny
    for key, j0 in active.items():
        i0, i1 = key
        boxes.append((X[i0], Y[j0], X[i1 + 1], Y[j], level))
    return boxes


def clean_corner_contacts(mask, rf_mask=None):
    """Break accidental diagonal-only contacts between separate copper islands.

    A cell-centre raster can turn a sub-cell gap between two physically separate
    conductors into a shared grid-node contact (``[[1,0],[0,1]]``).  openEMS
    treats such touching PEC sheets as galvanically joined.  Remove one of the
    two diagonal cells wherever two distinct 4-connected islands touch only at
    a corner; when one island is RF copper, trim the non-RF (ground) island.
    """
    from scipy.ndimage import label

    mask = mask.copy()
    if not mask.any():
        return mask, 0
    lab, n = label(mask)
    if n <= 1:
        return mask, 0
    sizes = np.bincount(lab.ravel())
    ny, nx = mask.shape
    remove = np.zeros_like(mask)

    for di, dj in ((1, 1), (1, -1)):
        y0a, y1a = max(0, -di), min(ny, ny - di)
        x0a, x1a = max(0, -dj), min(nx, nx - dj)
        ya = slice(y0a, y1a)
        yb = slice(y0a + di, y1a + di)
        xa = slice(x0a, x1a)
        xb = slice(x0a + dj, x1a + dj)
        a = mask[ya, xa]
        b = mask[yb, xb]
        la = lab[ya, xa]
        lb = lab[yb, xb]
        hit = a & b & (la != lb)
        if not hit.any():
            continue
        fa = rf_mask[ya, xa] if rf_mask is not None else np.zeros_like(a)
        fb = rf_mask[yb, xb] if rf_mask is not None else np.zeros_like(b)
        trim_a = hit & (((~fa) & fb) | ((fa == fb) & (sizes[la] >= sizes[lb])))
        trim_b = hit & ~trim_a
        remove[ya, xa] |= trim_a
        remove[yb, xb] |= trim_b

    removed = int(remove.sum())
    mask &= ~remove
    return mask, removed


def add_sheet(material, geom, grid, board_offset, level, priority=10,
              rf_geom=None, other_geom=None, apply_guard=False,
              guard_x=None, guard_dilate=1):
    X, Y = grid
    xc = 0.5 * (X[:-1] + X[1:])
    yc = 0.5 * (Y[:-1] + Y[1:])
    xx, yy = np.meshgrid(xc + board_offset[0], yc + board_offset[1])
    mask = sh.contains_xy(geom, xx, yy)
    rf_mask = sh.contains_xy(rf_geom, xx, yy) if rf_geom is not None else None
    if apply_guard and rf_mask is not None and other_geom is not None:
        from scipy.ndimage import binary_dilation
        other_mask = sh.contains_xy(other_geom, xx, yy)
        keep = binary_dilation(
            rf_mask, structure=np.ones((3, 3), bool), iterations=guard_dilate
        )
        if guard_x is not None:
            keep &= ~((yy > 104.6) & (xx < guard_x))
        other_mask &= ~keep
        mask = rf_mask | other_mask
    mask, removed = clean_corner_contacts(mask, rf_mask)
    boxes = mask_to_rect_boxes(mask, X, Y, level)
    for x0, y0, x1, y1, z in boxes:
        if x1 > x0 and y1 > y0:
            material.AddBox([x0, y0, z], [x1, y1, z], priority=priority)
    return len(boxes), int(mask.sum()), mask, removed


def parse_args():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--board", default=None)
    ap.add_argument("--rev", choices=["U", "W"], default=None)
    ap.add_argument("--pitch", type=float, default=0.10)
    ap.add_argument("--pilot", action="store_true")
    ap.add_argument("--post", action="store_true")
    ap.add_argument("--steps", type=int, default=None)
    ap.add_argument("--c13", type=float, default=None, help="farads; 0 omits")
    ap.add_argument("--c14", type=float, default=None, help="farads; 0 omits")
    ap.add_argument("--l2", type=float, default=None, help="henries; 0 omits")
    ap.add_argument("--l2-letype", type=int, choices=[0, 1], default=0,
                    help="L2 lumped element topology: 0=PARALLEL (default), 1=SERIES")
    ap.add_argument("--c13-kind", choices=["C", "L", "R"], default="C",
                    help="element type placed at C13 footprint (default C)")
    ap.add_argument("--c14-kind", choices=["C", "L", "R"], default="C",
                    help="element type placed at C14 footprint (default C)")
    ap.add_argument("--l2-kind", choices=["C", "L", "R"], default="L",
                    help="element type placed at L2 footprint (default L)")
    ap.add_argument("--lumped-geom", choices=["line", "sheet"], default="sheet",
                    help="lumped component footprint: full pad-width sheet with "
                         "PEC end caps (default) or legacy one-cell contact line")
    ap.add_argument("--no-w-bridge", action="store_true",
                    help="omit W synthetic 0-ohm copper bridge (for lumped L2 tests)")
    ap.add_argument("--u-bridge", action="store_true",
                    help="add synthetic copper bridge across U L2 gap (bare antenna)")
    ap.add_argument("--no-hood", action="store_true",
                    help="omit the Hood polymer even if the output name contains 'hood'")
    ap.add_argument("--hood", action="store_true",
                    help="include the Hood polymer even if the output name lacks 'hood'")
    ap.add_argument("--source", default="", help="source label written to XML")
    ap.add_argument("--zorig", action="store_true",
                    help="restore original hood-case explicit z lines")
    ap.add_argument("--guard", action="store_true",
                    help="restore original one-cell ground guard around RF")
    ap.add_argument("--guard-dilate", type=int, default=1)
    ap.add_argument("--zref", type=int, default=0,
                    help="1 = refine air/hood z lines; 2 = very fine")
    ap.add_argument("--no-align-port", action="store_true")
    ap.add_argument("--threads", type=int, default=4)
    return ap.parse_args()


def main():
    args = parse_args()
    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    # Infer revision / board path from the output or explicit args.
    rev = args.rev
    if rev is None:
        name = out.name
        for cand in ("U", "W"):
            if cand in name:
                rev = cand
                break
    assert rev in ("U", "W"), "pass --rev U/W"
    board = args.board or str(Path("..") / f"Rev{rev}" / "Keychain.kicad_pcb")
    if not Path(board).exists():
        # allow execution from inside Rotated-Tuned-UW/FullEM-clean
        board = str(Path(__file__).resolve().parent / board)

    # Physical board frame in openEMS is (kicad - [99.3, 70]).
    off = (99.3, 70.0)
    pitch = args.pitch
    h = 1.2 - 0.09
    dense_x = (5.5, 20.6)
    dense_y = (20.5, 40.5)
    X = smooth_axis_lines(*dense_x, 8.15, pitch, -40.0, 76.0)
    Y = smooth_axis_lines(*dense_y, 23.0, pitch, -40.0, 81.0)

    max_steps = args.steps or (26000 if args.pilot else 110000)
    fd = openEMS(NrTS=max_steps, EndCriteria=1e-5)
    fd.SetGaussExcite(2.45e9, 1.65e9)
    fd.SetBoundaryCond(["MUR"] * 6)
    cs = ContinuousStructure()
    fd.SetCSX(cs)
    m = cs.GetGrid()
    m.SetDeltaUnit(0.001)

    def box(mat, p, q, priority=10):
        mat.AddBox(p, q, priority=priority)

    fr = cs.AddMaterial(
        "FR4",
        epsilon=4.3,
        kappa=0.02 * 2 * np.pi * 2.45e9 * 8.854e-12 * 4.3,
    )
    box(fr, [-0.7, 0, -h], [36.1, 41, 0], 1)
    metal = cs.AddMetal("Copper")

    shapes = copper_exact(board, rev, w_bridge=not args.no_w_bridge, u_bridge=args.u_bridge)

    # Align two grid lines to the exact feed gap at x=107.45 mm (local 8.15):
    # ground-pour edge and start of the RF trace.  Without this the 50-ohm
    # sheet model can snap the 0.16 mm gap to 0.1 or 0.2 mm and the port can
    # accidentally overlap the ground sheet.
    from shapely.geometry import LineString

    feed_line = LineString([(107.45, 91.5), (107.45, 93.5)])
    gi = shapes["B.Cu_other"].intersection(feed_line)
    ri = shapes["B.Cu_rf"].intersection(feed_line)

    def _pieces(g):
        if g.is_empty:
            return []
        return list(g.geoms) if hasattr(g, "geoms") else [g]

    gy = max(
        (seg.bounds[3] for seg in _pieces(gi) if seg.bounds[3] <= 93.0),
        default=92.7888,
    )
    ry = min(
        (seg.bounds[1] for seg in _pieces(ri) if seg.bounds[1] >= 92.5),
        default=92.95,
    )
    required = [gy - 70.0, ry - 70.0]
    if args.no_align_port:
        required = [float(Y[np.argmin(np.abs(Y - req))]) for req in required]
        print(
            f"unaligned feed edges board y={gy:.4f},{ry:.4f} "
            f"local port {required[0]:.4f} -> {required[1]:.4f}",
            flush=True,
        )
    else:
        pruned = [
            y
            for y in Y
            if all(abs(y - req) > 0.55 * pitch for req in required)
        ]
        Y = np.unique(np.r_[pruned, required])
        print(
            f"aligned feed edges board y={gy:.4f},{ry:.4f} "
            f"local port {required[0]:.4f} -> {required[1]:.4f}",
            flush=True,
        )

    masks = {}
    for layer in ("F.Cu", "B.Cu"):
        level = 0.0 if layer == "F.Cu" else -h
        nbox, ncell, mask, removed = add_sheet(
            metal, shapes[layer], (X, Y), off, level, 10,
            rf_geom=shapes[layer + "_rf"],
            other_geom=shapes[layer + "_other"],
            apply_guard=args.guard,
            guard_x=(106.92 if rev == "W" else 106.72),
            guard_dilate=args.guard_dilate,
        )
        masks[layer] = mask
        print(
            f"{layer} sheet boxes {nbox} cells {ncell} area {ncell*pitch*pitch:.2f} mm2 "
            f"corner-trimmed {removed}",
            flush=True,
        )

    for x, y in shapes["posts"]:
        xm = X[np.argmin(np.abs(X - (x - off[0])))]
        ym = Y[np.argmin(np.abs(Y - (y - off[1])))]
        box(metal, [xm, ym, -h], [xm, ym, 0.0], 10)

    # Same conducting envelopes as the original model.
    box(metal, [24.83, 35.2, -h - 3.345], [33.77, 42, -h])
    box(metal, [6.5, 2.5, -h - 7.755], [26.5, 32.5, -h - 2.755])
    box(metal, [0, 0.75, 2.1], [35.4, 34.25, 2.1])
    box(metal, [31.55, 13.2, -h - 4.58], [38.55, 17.7, -h])

    use_hood = ("hood" in out.name or args.hood) and not args.no_hood
    print(f"hood polymer {'ON' if use_hood else 'OFF'}", flush=True)
    if use_hood:
        polymer = cs.AddMaterial(
            "Hood",
            epsilon=2.8,
            kappa=0.018 * 2 * np.pi * 2.45e9 * 8.854e-12 * 2.8,
        )
        profile_path = Path(__file__).resolve().parent / "profile.json"
        for yy, z1, z2 in json.loads(profile_path.read_text()):
            box(polymer, [1.85, yy, z1], [23.35, yy + 0.5, z2], 2)

    # Exact Z stack from original model, smoothed only on Z.
    m.AddLine("x", X)
    m.AddLine("y", Y)
    zlines = [
        -41,
        -h - 7.755,
        -h - 3.345,
        -h - 2.755,
        *np.linspace(-h, 0, 6),
        2.1,
        42,
    ]
    if args.zorig or args.zref:
        zlines = sorted(set(zlines + [
            -11.4, -9.6, -6, -2.2, 1, 3.3, 4, 5, 6, 6.8,
        ]))
    if args.zref >= 1:
        zlines = sorted(set(zlines + list(np.arange(0.5, 5.0, 0.5)) + [5.6, 6.2]))
    if args.zref == 2:
        zlines = sorted(set(
            zlines + list(np.arange(0.2, 5.0, 0.2)) + list(np.arange(5.2, 6.8, 0.2))
        ))
    if args.zref >= 3:
        zlines = sorted(set(
            zlines + list(np.arange(0.1, 6.8, 0.1))
        ))
    m.AddLine("z", zlines)
    m.SmoothMeshLines("z", 4.6, 1.45)

    # Ideal matching components, placed across the *rasterised* copper gap
    # between their two pads.  A box centred on the pad centres spills into the
    # PEC pads, so openEMS scales the component over more grid edges than the
    # gap actually has while only the gap edges remain active.  That inflates
    # shunt C and reduces series L by the ratio of box cells to gap cells.
    def pad_center(ref, name):
        for p in shapes["pads"][ref]:
            if p["name"] == name:
                return p["x"] - off[0], p["y"] - off[1]
        raise KeyError((ref, name))

    def gap_box(ref, n1, n2, layer="B.Cu"):
        """Axis-aligned box spanning exactly the empty raster cells between pads."""
        mask = masks[layer]
        xc = 0.5 * (X[:-1] + X[1:])
        yc = 0.5 * (Y[:-1] + Y[1:])
        p1 = pad_center(ref, n1)
        p2 = pad_center(ref, n2)
        dx, dy = p2[0] - p1[0], p2[1] - p1[1]
        if abs(dx) >= abs(dy):
            axis = "x"
            x1, x2 = sorted((p1[0], p2[0]))
            ym = 0.5 * (p1[1] + p2[1])
            jline = int(np.argmin(np.abs(Y - ym)))
            yline = float(Y[jline])
            j = int(np.argmin(np.abs(yc - yline)))
            i1 = int(np.argmin(np.abs(xc - p1[0])))
            i2 = int(np.argmin(np.abs(xc - p2[0])))
            if i1 > i2:
                i1, i2 = i2, i1
            if not mask[j, i1] or not mask[j, i2]:
                raise RuntimeError(
                    f"pad centre not copper for {ref} {n1}/{n2} at row {j}: "
                    f"{mask[j, i1]}/{mask[j, i2]}"
                )
            ie = i1
            while ie + 1 < i2 and mask[j, ie + 1]:
                ie += 1
            ks = i2
            while ks - 1 > ie and mask[j, ks - 1]:
                ks -= 1
            if ie + 1 >= ks:
                raise RuntimeError(f"no raster gap for {ref} {n1}/{n2}")
            if mask[j, ie + 1 : ks].any():
                raise RuntimeError(f"unexpected copper inside gap for {ref}")
            # Full-width span: contiguous pad rows where copper exists on both
            # sides of the gap.  The legacy line box touched the pads at one
            # mesh node only (and its Caps=1 end planes had zero length).
            j0 = j1 = j
            if args.lumped_geom == "sheet":
                if not (mask[j, ie] and mask[j, ks]):
                    raise RuntimeError(f"no pad copper beside gap for {ref}")
                while j0 > 0 and mask[j0 - 1, ie] and mask[j0 - 1, ks]:
                    j0 -= 1
                while j1 + 1 < len(yc) and mask[j1 + 1, ie] and mask[j1 + 1, ks]:
                    j1 += 1
                q0 = [float(X[ie + 1]), float(Y[j0]), -h]
                q1 = [float(X[ks]), float(Y[j1 + 1]), -h]
                span = f" width y {Y[j0]:.4f}->{Y[j1+1]:.4f} ({j1-j0+1} cells)"
            else:
                q0 = [float(X[ie + 1]), yline, -h]
                q1 = [float(X[ks]), yline, -h]
                span = ""
            desc = (
                f"{ref} {axis} gap {X[ie+1]:.4f}->{X[ks]:.4f} "
                f"({ks-ie-1} cells, {x2-x1:.3f} mm pad pitch){span}"
            )
        else:
            axis = "y"
            xm = 0.5 * (p1[0] + p2[0])
            iline = int(np.argmin(np.abs(X - xm)))
            xline = float(X[iline])
            i = int(np.argmin(np.abs(xc - xline)))
            j1 = int(np.argmin(np.abs(yc - p1[1])))
            j2 = int(np.argmin(np.abs(yc - p2[1])))
            if j1 > j2:
                j1, j2 = j2, j1
            if not mask[j1, i] or not mask[j2, i]:
                raise RuntimeError(
                    f"pad centre not copper for {ref} {n1}/{n2} at col {i}: "
                    f"{mask[j1, i]}/{mask[j2, i]}"
                )
            je = j1
            while je + 1 < j2 and mask[je + 1, i]:
                je += 1
            ks = j2
            while ks - 1 > je and mask[ks - 1, i]:
                ks -= 1
            if je + 1 >= ks:
                raise RuntimeError(f"no raster gap for {ref} {n1}/{n2}")
            if mask[je + 1 : ks, i].any():
                raise RuntimeError(f"unexpected copper inside gap for {ref}")
            i0 = i1 = i
            if args.lumped_geom == "sheet":
                if not (mask[je, i] and mask[ks, i]):
                    raise RuntimeError(f"no pad copper beside gap for {ref}")
                while i0 > 0 and mask[je, i0 - 1] and mask[ks, i0 - 1]:
                    i0 -= 1
                while i1 + 1 < len(xc) and mask[je, i1 + 1] and mask[ks, i1 + 1]:
                    i1 += 1
                q0 = [float(X[i0]), float(Y[je + 1]), -h]
                q1 = [float(X[i1 + 1]), float(Y[ks]), -h]
                span = f" width x {X[i0]:.4f}->{X[i1+1]:.4f} ({i1-i0+1} cells)"
            else:
                q0 = [xline, float(Y[je + 1]), -h]
                q1 = [xline, float(Y[ks]), -h]
                span = ""
            desc = (
                f"{ref} {axis} gap {Y[je+1]:.4f}->{Y[ks]:.4f} "
                f"({ks-je-1} cells, {abs(p2[1]-p1[1]):.3f} mm pad pitch){span}"
            )
        print("lumped", desc, flush=True)
        return q0, q1

    def add_lumped(name, kind, value, ref, n1, n2, letype=0):
        if value is None or value <= 0:
            return
        direction = "y" if ref == "L2" else "x"
        if kind == "C":
            le = cs.AddLumpedElement(name, C=value, ny=direction, caps=True,
                                     LEtype=letype)
        elif kind == "L":
            le = cs.AddLumpedElement(name, L=value, ny=direction, caps=True,
                                     LEtype=letype)
        else:
            le = cs.AddLumpedElement(name, R=value, ny=direction, caps=True,
                                     LEtype=letype)
        q0, q1 = gap_box(ref, n1, n2)
        box(le, q0, q1, 18)

    # Default BOM values unless overridden on CLI.
    c13_default = 1.5e-12 if rev == "U" else 0.0
    c14_default = 1.5e-12 if rev == "U" else 0.0
    l2_default = 2.4e-9 if rev == "U" else None  # W link is copper unless --l2
    c13 = c13_default if args.c13 is None else args.c13
    c14 = c14_default if args.c14 is None else args.c14
    l2 = l2_default if args.l2 is None else args.l2
    if rev == "U" or args.c13 is not None:
        add_lumped("C13", args.c13_kind, c13, "C13", "2", "1")
    if rev == "U" or args.c14 is not None:
        add_lumped("C14", args.c14_kind, c14, "C14", "2", "1")
    if rev == "U" and l2 and not args.u_bridge:
        add_lumped("L2", args.l2_kind, l2, "L2", "1", "2",
                   letype=args.l2_letype)
    elif rev == "W" and args.l2:
        # For a future W L2 build; not used for the default 0R copper link.
        add_lumped("L2", args.l2_kind, args.l2, "L2", "1", "2",
                   letype=args.l2_letype)

    # Port: exactly spans the physical feed gap from ground-pour edge to RF
    # trace start at x=8.15 local (grid lines were aligned to these edges).
    port_y0 = float(required[0])
    port_y1 = float(required[1])
    print(f"port y {port_y0:.4f} -> {port_y1:.4f} gap {port_y1-port_y0:.4f}", flush=True)
    port = fd.AddLumpedPort(
        1,
        50,
        [8.15, port_y0, -h],
        [8.15, port_y1, -h],
        "y",
        1.0,
        priority=20,
    )

    for d in "xyz":
        a = m.GetLines(d)
        print(d, len(a), min(np.diff(a)), flush=True)
    print(
        "cells",
        (len(X) - 1) * (len(Y) - 1) * (len(m.GetLines("z")) - 1),
        flush=True,
    )
    cs.Write2XML(str(out / "model.xml"))
    if args.post:
        return
    if not args.post:
        fd.Run(str(out), numThreads=args.threads, cleanup=False)

    f = np.arange(1000, 3901) * 1e6
    port.CalcPort(str(out), f)
    s = port.uf_ref / port.uf_inc
    z = port.uf_tot / port.if_tot
    db = 20 * np.log10(abs(s))
    np.savetxt(
        out / "s11.csv",
        np.c_[f / 1e6, db, z.real, z.imag],
        delimiter=",",
        header="MHz,S11_dB,R_ohm,X_ohm",
    )
    for i in [np.argmin(db), 1400, 1442, 1484]:
        print(f[i] / 1e6, db[i], z[i], flush=True)


if __name__ == "__main__":
    main()
