"""Exact-ish copper extraction for the corrected openEMS model.

Compared with the original geom.py this module:
  * keeps the full copper union per layer (RF + all other copper), with the
    intentional F.Cu antenna short-pad overlap preserved;
  * removes a small ground sliver under the W 0R link with the same keep-out
    used on U so the synthetic link cannot touch ground;
  * returns component pad centres so lumped elements can be placed at the
    actual footprints rather than hand-snapped node coordinates.
"""
import math
from pathlib import Path

import numpy as np
import shapely as sh
import sexpdata as sp
from sexpdata import loads
from shapely.geometry import LineString, Point, Polygon, box


def ls(a, k):
    return [i for i in a if isinstance(i, list) and str(i[0]) == k]


def g(a, k):
    return next(iter(ls(a, k)), [None, ""])


def val(a, k):
    return g(a, k)[1]


def _pad_shape(X, Y, W, H, kind):
    if kind == "circle":
        return Point(X, Y).buffer(W / 2)
    return box(X - W / 2, Y - H / 2, X + W / 2, Y + H / 2)


def load_board(pcb_path):
    return loads(Path(pcb_path).read_text())


def copper_exact(pcb_path, rev, w_bridge=True, u_bridge=False):
    """Return {'F.Cu': geom, 'B.Cu': geom, 'posts': [...], 'pads': {...}}.

    Coordinates are KiCad board millimetres.  The caller converts to the model
    frame with x_model = x_board - 99.3, y_model = y_board - 70.
    """
    b = load_board(pcb_path)
    layers = {"F.Cu": [], "B.Cu": []}
    rf = {"F.Cu": [], "B.Cu": []}
    posts = []
    pads = {}

    def add(layer, geom, net=""):
        for k in ("F.Cu", "B.Cu"):
            if layer in (k, "*.Cu"):
                if net in ("/ANT", "/RF"):
                    rf[k].append(geom)
                else:
                    layers[k].append(geom)

    for zone in ls(b, "zone"):
        for poly in ls(zone, "filled_polygon"):
            add(
                val(poly, "layer"),
                Polygon([q[1:] for q in ls(g(poly, "pts"), "xy")]).buffer(0),
            )

    for seg in ls(b, "segment"):
        add(
            val(seg, "layer"),
            LineString([g(seg, "start")[1:], g(seg, "end")[1:]]).buffer(
                val(seg, "width") / 2
            ),
            val(seg, "net"),
        )

    for via in ls(b, "via"):
        xy = g(via, "at")[1:]
        posts.append(xy)
        add("*.Cu", Point(*xy).buffer(val(via, "size") / 2), val(via, "net"))

    for fp in ls(b, "footprint"):
        x, y, *rot = g(fp, "at")[1:]
        ang = math.radians(rot[0] if rot else 0)
        ref = None
        for prop in ls(fp, "property"):
            if len(prop) >= 3 and prop[1] == "Reference":
                ref = prop[2]
        for rect in ls(fp, "fp_rect"):
            if val(rect, "layer") == "F.Cu":
                p1 = np.array(g(rect, "start")[1:]) + [x, y]
                p2 = np.array(g(rect, "end")[1:]) + [x, y]
                add("F.Cu", box(*p1, *p2), "/ANT")
        for pad in ls(fp, "pad"):
            u, w, *pk = g(pad, "at")[1:]
            X = x + u * math.cos(ang) + w * math.sin(ang)
            Y = y + w * math.cos(ang) - u * math.sin(ang)
            W, H = g(pad, "size")[1:]
            if pk and pk[0] % 180:
                W, H = H, W
            if str(pad[2]) == "np_thru_hole":
                continue
            net = val(pad, "net")
            shape = _pad_shape(X, Y, W, H, str(pad[3]))
            add(val(pad, "layers"), shape, net)
            if str(pad[2]) == "thru_hole":
                posts.append([X, Y])
            if ref:
                pads.setdefault(ref, []).append(
                    {
                        "name": str(pad[1]),
                        "x": X,
                        "y": Y,
                        "w": W,
                        "h": H,
                        "net": net,
                        "layers": val(pad, "layers"),
                    }
                )

    # W represents the fitted 0R link with a synthetic copper bridge.
    # Disable this when validating populated L2/C13/C14 matching parts so the
    # bridge does not short across the lumped inductor.
    if rev == "W" and w_bridge:
        add("B.Cu", box(107.30, 95.25, 107.60, 96.21), "/RF")
    # Optional U link across the L2 gap for bare-antenna de-embedding.
    if rev == "U" and u_bridge:
        add("B.Cu", box(107.30, 95.25, 107.60, 96.21), "/RF")

    out = {}
    for layer in ("F.Cu", "B.Cu"):
        a = sh.union_all(rf[layer])
        z = sh.union_all(layers[layer])
        if layer == "B.Cu":
            # Same rear-pour keep-out under L2 as Rev U.  On W this removes the
            # isolated ground sliver that the synthetic 0R bridge would
            # otherwise touch.
            z = z.difference(box(107.05, 95.54, 107.85, 95.92))
        # F.Cu A/Z overlap exactly at the intentional IFA short pad (pad 2).
        out[layer] = sh.union_all([a, z])
        out[layer + "_rf"] = a
        out[layer + "_other"] = z
        inter = a.intersection(z)
        print(
            layer,
            "RF area",
            round(a.area, 3),
            "other",
            round(z.area, 3),
            "overlap",
            round(inter.area, 4),
            "distance",
            round(a.distance(z), 4),
        )
    out["posts"] = posts
    out["pads"] = pads
    return out
