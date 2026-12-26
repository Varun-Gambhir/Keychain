"""Kitty keychain enclosure v3.5 (solid back cover outside the board footprint, seamless ear roots) for Keychain Rev J (36.8 x 41 board, 4 holes, PCB antenna bottom-right).
Coordinates = Keychain-assembly.step (X right, Y up, front view from +Z)."""
import cadquery as cq
import math

CX, CY = 17.7, -20.5
CL = 0.3
Z_FRONT = 7.63            # glass top 5.83 + 0.2 + 1.6 wall
Z_FWALL_IN = 6.03
Z_SPLIT = -1.0

def W(z=0):
    return cq.Workplane("XY").workplane(offset=z)

def closed_wire(pts):
    """closed wire from two open splines (avoids single periodic-seam faces that break booleans)"""
    n = len(pts); h = n // 2
    e1 = cq.Edge.makeSpline(pts[:h + 1])
    e2 = cq.Edge.makeSpline(pts[h:] + [pts[0]])
    return cq.Wire.assembleEdges([e1, e2])


# ---------------- head outline (minimal chin) ----------------
half = [(0, 21.6), (8, 21.5), (16.2, 20.6), (21.7, 17.0), (23.2, 9.5), (23.4, 1),
        (23.5, -6), (23.0, -13.0), (21.0, -18.2), (13.5, -21.2)]
pts_rel = half + [(0, -21.6)] + [(-x, y) for (x, y) in reversed(half[1:])]
VS = 24.6 / 21.6
pts_rel = [(x, y * VS) for x, y in pts_rel]
def outline_wire(scale, z):
    p = [(CX + x * scale, CY + y * scale) for x, y in pts_rel]
    return W(z).spline(p, periodic=True, includeCurrent=False).close().wire().val()

def head_prism(z0, z1, scale=1.0):
    p = [(CX + x * scale, CY + y * scale) for x, y in pts_rel]
    return W(z0).spline(p, periodic=True, includeCurrent=False).close().extrude(z1 - z0)

# front part: prism from split to face, big soft front edge
# front: straight side wall up to Z 2.2, then a true quarter-ellipse into the flat face (no S-curve)
_FR_Z0, _FR_K = 2.2, 0.14
def _front_scale(z):
    u = min(1.0, max(0.0, (z - _FR_Z0) / (Z_FRONT - _FR_Z0)))
    return 1 - _FR_K * (1 - math.sqrt(max(0.0, 1 - u * u)))
FRONT_SECTIONS = [(z, _front_scale(z)) for z in (_FR_Z0, 3.4, 4.5, 5.4, 6.1, 6.7, 7.1, 7.38, 7.54, Z_FRONT)]
front_body = (head_prism(Z_SPLIT, _FR_Z0 + 0.0)
              .union(cq.Workplane("XY").add(cq.Solid.makeLoft([outline_wire(sc, z) for z, sc in FRONT_SECTIONS], False))))

# back part: smooth pillow dome (battery bulge room + premium feel)
def _dome(z_top, depth, scale0, n=2.5, ds=(0, 3, 6, 8.5, 10.5, 12, 13.1, 13.9, 14.4, 14.6)):
    secs = []
    for d in ds:
        dd = min(d, depth - 0.012)
        s = (1 - (dd / depth) ** n) ** (1 / n)
        secs.append((z_top - dd, scale0 * s))
    return secs
BACK_SECTIONS = _dome(-1.0, 11.4, 1.0, n=3.0, ds=(0, 2.2, 4.4, 6.3, 7.9, 9.1, 10.0, 10.6, 11.0, 11.24, 11.35, 11.388))
def loft(sections):
    return cq.Workplane("XY").add(cq.Solid.makeLoft([outline_wire(s, z) for z, s in reversed(sections)], False))
BACK_WALL = 1.8
def _offset_section(sc, z, off, n=64):
    """sample the scaled outline and offset inward along normals -> clean 2-edge spline wire"""
    wr = outline_wire(sc, 0)
    P = [wr.positionAt(i / n) for i in range(n)]
    out = []
    # orientation: signed area
    A = sum(P[i].x * P[(i + 1) % n].y - P[(i + 1) % n].x * P[i].y for i in range(n))
    sg = 1 if A > 0 else -1
    for i in range(n):
        p0, p1 = P[i - 1], P[(i + 1) % n]
        tx, ty = p1.x - p0.x, p1.y - p0.y
        L = (tx * tx + ty * ty) ** 0.5
        nx, ny = -ty / L * sg, tx / L * sg          # inward normal
        out.append(cq.Vector(P[i].x + nx * off, P[i].y + ny * off, z))
    return closed_wire(out)
BACK_WALL = 1.8
def inner_loft():
    ws = [_offset_section(sc, z + BACK_WALL, BACK_WALL) for z, sc in reversed(BACK_SECTIONS[:-2])]
    ws.append(_offset_section(1.0, 0.5, BACK_WALL))
    return cq.Workplane("XY").add(cq.Solid.makeLoft(ws, False))
back_body = loft(BACK_SECTIONS)

# ---------------- tapered fluffy ears (loft of ellipses along ear axis) ----------------
import math
EAR_BASE = (-11.4, 14.2)      # rel, left ear (front view); moved inward = wider toward centre
EAR_TIP = (-15.2, 34.6)       # longer, slightly pointier
#            t     width  thick  z-centre   (thick -> thin away from the face)
# smooth analytic taper (no loft overshoot): width / thickness fall off toward a rounded tip
def _ear_w(t): return 21.8 * max(0.0, 1 - t ** 2.2) ** 0.55
def _ear_h(t): return 15.0 * max(0.0, 1 - t ** 1.8) ** 0.60
def _ear_zc(t): return -0.9 + 0.8 * t
EAR_TS = [0.0, 0.12, 0.25, 0.38, 0.50, 0.61, 0.71, 0.80, 0.87, 0.925, 0.96, 0.982, 0.994]
EAR_PROF = [(t, _ear_w(t), _ear_h(t), _ear_zc(t)) for t in EAR_TS]
EAR_FRONT_FRAC = 0.32     # front half flatter, back half bulges (taper + fluffy back)
def ear_frame(sign, t):
    bx, by = EAR_BASE; tx, ty = EAR_TIP
    if sign > 0: bx, tx = -bx, -tx
    ax, ay = tx - bx, ty - by
    L = math.hypot(ax, ay); ux, uy = ax / L, ay / L
    o = (CX + bx + ax * t, CY + by + ay * t)
    return o, (ux, uy), (-uy, ux), L

def ear_section(sign, t, w, h, zc, kw=1.0, kh=1.0, dz=0.0):
    o, u, xd, L = ear_frame(sign, t)
    a = w * kw / 2
    bf, bb = h * kh * EAR_FRONT_FRAC, h * kh * (1 - EAR_FRONT_FRAC)
    zf = zc + h / 2 + dz                       # crest of the front stays where it was
    z0 = zf - bf
    pts = []
    for i in range(48):
        ph = 2 * math.pi * i / 48
        v = a * math.cos(ph); sn = math.sin(ph)
        z = z0 + (bf if sn > 0 else bb) * sn
        pts.append(cq.Vector(o[0] + xd[0] * v, o[1] + xd[1] * v, z))
    return closed_wire(pts)

def ear_geom(t):
    for a, b in zip(EAR_PROF, EAR_PROF[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / (b[0] - a[0])
            return [a[i] + (b[i] - a[i]) * f for i in range(4)]

def ear_solid(sign):
    return cq.Workplane("XY").add(cq.Solid.makeLoft(
        [ear_section(sign, *p) for p in EAR_PROF], False))

def ear_surface_z(t, front=True):
    _, w, h, zc = ear_geom(t)
    zf = zc + h / 2
    return zf if front else zf - h

def ellipsoid(cx, cy, cz, a, b, c, ang):
    from OCP.gp import gp_GTrsf, gp_Mat
    from OCP.BRepBuilderAPI import BRepBuilderAPI_GTransform
    sph = cq.Solid.makeSphere(1.0, angleDegrees1=-90, angleDegrees2=90)
    g = gp_GTrsf(); g.SetVectorialPart(gp_Mat(a, 0, 0, 0, b, 0, 0, 0, c))
    e = cq.Shape.cast(BRepBuilderAPI_GTransform(sph.wrapped, g, True).Shape())
    return cq.Workplane("XY").add(e.rotate((0, 0, 0), (0, 0, 1), ang).translate((cx, cy, cz)))

# ---- inner-ear bowl ----------------------------------------------------------------
# rim (flat ear surface left at the edge): 0.35 mm everywhere, 0.55 mm along the OUTER edge,
# 0.35 mm at the tip and at the base where the ear meets the head.
RIM_IN, RIM_OUT, RIM_TIP, RIM_BASE = 0.8, 1.0, 1.1, 0.8
SCOOP_EXP = 1.7          # >1: bowl leaves the rim tangentially -> rolled, rounded lip (FDM friendly)

def _head_poly():
    wr = outline_wire(1.0, 0)
    return [(p.x, p.y) for p in (wr.positionAt(i / 200) for i in range(200))]
def _inside(poly, x, y):
    c = False; n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c
_HP = _head_poly()
def _t_head(sign):
    """where the ear centre-line leaves the head outline"""
    t = 0.2
    while t < 0.9:
        o, u, xd, L = ear_frame(sign, t)
        if not _inside(_HP, o[0], o[1]):
            return t
        t += 0.002
    return 0.5

def _depth(t, th, L):
    # ramps in over ~1.2 mm above the head line, ~4.6 mm deep through the middle, eases out to the tip
    tip_t = 1.0 - RIM_TIP / L - 0.004
    x = (t - th) / (tip_t - th)
    x = min(max(x, 0.0), 1.0)
    ramp_in = min(1.0, (t - th) * L / 2.4 + 0.2)
    return 3.6 * ramp_in * (math.sin(math.pi * min(1.0, x * 0.92 + 0.08)) ** 0.75)

def ear_scoop(sign):
    """inner-ear bowl: starts at the rim on every edge, curves smoothly to the floor"""
    o0, u0, xd0, L = ear_frame(sign, 0.5)
    th = _t_head(sign) - 0.03                  # start just inside the head line (trimmed by the base rim below)
    tip_t = 1.0 - RIM_TIP / L
    ts = [th + (tip_t - th) * k / 8 for k in range(9)]
    # which lateral direction is "outer" (away from the face centre line)?
    outer_pos = (o0[0] + xd0[0] - CX) ** 2 > (o0[0] - xd0[0] - CX) ** 2
    secs = []
    for t in ts:
        _, w, h, zc = ear_geom(t)
        o, u, xd, _L = ear_frame(sign, t)
        a_e = w / 2; bf = h * EAR_FRONT_FRAC; zf = zc + h / 2; z0 = zf - bf
        r_pos, r_neg = (RIM_OUT, RIM_IN) if outer_pos else (RIM_IN, RIM_OUT)
        vp, vn = max(a_e - r_pos, 0.3), -max(a_e - r_neg, 0.3)
        vm, hw = (vp + vn) / 2, (vp - vn) / 2
        d = max(_depth(t, th, L), 0.15)
        def zs(v):
            return z0 + bf * math.sqrt(max(0.0, 1 - (v / a_e) ** 2))
        n = 30
        bot = []
        for i in range(n + 1):
            v = vn + (vp - vn) * i / n
            f = max(0.0, 1 - ((v - vm) / hw) ** 2) ** SCOOP_EXP
            bot.append(cq.Vector(o[0] + xd[0] * v, o[1] + xd[1] * v, zs(v) - d * f - 0.04))
        P = lambda v, z: cq.Vector(o[0] + xd[0] * v, o[1] + xd[1] * v, z)
        top = zf + 3.0
        e = [cq.Edge.makeSpline(bot),
             cq.Edge.makeLine(bot[-1], P(vp, top)),
             cq.Edge.makeLine(P(vp, top), P(vn, top)),
             cq.Edge.makeLine(P(vn, top), bot[0])]
        secs.append(cq.Wire.assembleEdges(e))
    bowl = cq.Workplane("XY").add(cq.Solid.makeLoft(secs, False))
    # keep a 0.35 mm rim where the ear meets the head
    grow = _offset_section(1.0, -20, -RIM_BASE)
    head_plus = cq.Workplane("XY").add(cq.Solid.extrudeLinear(cq.Face.makeFromWires(grow), cq.Vector(0, 0, 40)))
    return bowl.cut(head_plus)

# ---------------- cavities ----------------
def rrect(x0, x1, y0, y1, r, z0, z1):
    return (W(z0).center((x0 + x1) / 2, (y0 + y1) / 2)
            .rect(x1 - x0, y1 - y0).extrude(z1 - z0).edges("|Z").fillet(r))

BX0, BX1, BY0, BY1 = -0.70 - CL, 36.10 + CL, -41.0 - CL, 0.0 + CL
board_cav = rrect(BX0, BX1, BY0, BY1, 2.55, -5.3, Z_FWALL_IN)   # deepest rear part (JP1) -4.79

# full rectangular display window: glass X 0.45..34.95, Y -29..-6
GX0, GX1, GY0, GY1 = 0.45, 34.95, -29.0, -6.0
WIN_M = 0.35
WX, WY = (GX0 + GX1) / 2, (GY0 + GY1) / 2
WW, WH, WR = GX1 - GX0 - 2 * WIN_M, GY1 - GY0 - 2 * WIN_M, 1.2
def rr_wire(w, h, r, z):
    return (W(z).center(WX, WY).rect(w, h).extrude(0.01).edges("|Z").fillet(r).faces("<Z").wires().val())
window = W(Z_FWALL_IN - 0.1).center(WX, WY).rect(WW, WH).extrude(3).edges("|Z").fillet(WR)
bevel = cq.Workplane("XY").add(cq.Solid.makeLoft([rr_wire(WW, WH, WR, Z_FRONT - 0.7),
                                                   rr_wire(WW + 2.0, WH + 2.0, WR + 1.0, Z_FRONT + 0.3)]))

USB_X = 10.70
USB_Z = -1.74
usb_hole = (cq.Workplane("XZ").workplane(offset=41.05).center(USB_X, USB_Z)
            .rect(12.6, 6.8).extrude(12).edges("|Y").fillet(3.0))
usb_recess = usb_hole

HOLES = [(2.50, -3.25), (32.90, -31.75), (2.50, -31.75)]   # M2 screws: H1, H3 (nylon, near antenna), H4
KEYH = (32.90, -3.25)                                    # key ring through H2 (top-right): hangs upright

def ring(o_in, o_out, z0, z1):
    outer = rrect(BX0 - o_out, BX1 + o_out, BY0 - o_out, BY1 + o_out, 2.55 + o_out, z0, z1)
    inner = rrect(BX0 - o_in, BX1 + o_in, BY0 - o_in, BY1 + o_in, 2.55 + o_in, z0 - 1, z1 + 1)
    return outer.cut(inner)

# ---------------- whole body ----------------
ears = ear_solid(-1).union(ear_solid(+1))
_hp = cq.Workplane("XY").add(cq.Solid.extrudeLinear(cq.Face.makeFromWires(_offset_section(1.0, -50, 0.4)), cq.Vector(0, 0, 100)))  # 0.4 mm inside the outline -> ears overlap & fuse
_ears_out = ears                                            # v3.5: ears grow out of the head without a trim seam
_wmax = max(abs(x) for x, y in pts_rel)
_ears_out = _ears_out.intersect(W(-50).center(CX, CY + 30).rect(2 * _wmax, 120).extrude(100))
body = front_body.union(back_body).union(_ears_out)
for s in (-1, 1):
    body = body.cut(ear_scoop(s))

# key ring through mounting hole H2 (top-right, away from touch ear and antenna): one bore through case + stack
KEY_HOLE = (KEYH[0], KEYH[1], 1.2)
def key_bore():
    return W(-40).center(KEY_HOLE[0], KEY_HOLE[1]).circle(KEY_HOLE[2]).extrude(80)
def key_chamfers():
    c1 = cq.Solid.makeCone(KEY_HOLE[2] + 0.6, KEY_HOLE[2], 0.6, cq.Vector(KEY_HOLE[0], KEY_HOLE[1], Z_FRONT), cq.Vector(0, 0, -1))
    return cq.Workplane("XY").add(c1)

# ---------------- front shell ----------------
front = body.intersect(W(Z_SPLIT).rect(300, 300).extrude(50))
front = front.cut(board_cav).cut(window).cut(bevel).cut(usb_hole).cut(usb_recess)
for (hx, hy) in HOLES:
    boss = W(4.45).center(hx, hy).circle(2.3).extrude(Z_FWALL_IN - 4.45 + 0.2)
    front = front.union(boss).cut(W(4.0).center(hx, hy).circle(0.85).extrude(7.0 - 4.0))
_kb = W(4.45).center(KEYH[0], KEYH[1]).circle(2.4).extrude(Z_FWALL_IN - 4.45 + 0.2)
front = front.union(_kb).cut(key_bore()).cut(key_chamfers())
# whiskers: three soft engraved grooves each side, fanning outward below the display
WHISK_Y = -35.2
def whisker(side, dy, ang):
    L = 8.4
    dx_, dy_ = side * math.cos(math.radians(ang)), math.sin(math.radians(ang))
    x0, y0 = CX + side * 4.6, WHISK_Y + dy
    cx_, cy_ = x0 + dx_ * L / 2, y0 + dy_ * L / 2
    return (cq.Workplane("XY").workplane(offset=Z_FRONT - 0.45).center(cx_, cy_)
            .slot2D(L, 0.75, angle=math.degrees(math.atan2(dy_, dx_))).extrude(2))
_wh = None
for side in (-1, 1):
    for dy, ang in ((1.9, 9), (0.0, 0), (-1.9, -9)):
        g = whisker(side, dy, ang)
        _wh = g if _wh is None else _wh.union(g)
front = front.cut(_wh)
LIP_C = 0.15
front = front.cut(ring(-0.01, 1.0, Z_SPLIT - 0.1, 0.8))

# ---------------- back cover ----------------
back = body.intersect(W(Z_SPLIT - 50).rect(300, 300).extrude(50))
inner_dome = inner_loft()
_foot = rrect(BX0, BX1, BY0, BY1, 2.55, -40, 10)          # board footprint (incl. 0.3 mm clearance)
back = back.cut(inner_dome.intersect(_foot)).cut(board_cav)   # solid everywhere outside the footprint
_fill = back_body.intersect(W(-3.6).rect(300, 300).extrude(Z_SPLIT + 3.6)).cut(
    rrect(BX0 - LIP_C, BX1 + LIP_C, BY0 - LIP_C, BY1 + LIP_C, 2.55 + LIP_C, -10, 5))
back = back.union(_fill)
back = back.union(ring(LIP_C, 1.0 - LIP_C, Z_SPLIT - 0.5, 0.6))

# touch pocket in back of LEFT ear (front view) — E1 at (10.2,-4.4)
FOIL = dict(skin=0.9, thick=1.15, halfwidth=3.6, t0=0.18, t1=0.74)
def ear_param(t):
    for a, b in zip(EAR_PROF, EAR_PROF[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / (b[0] - a[0])
            return [a[i] + (b[i] - a[i]) * f for i in range(4)]
_TH_FOIL = _t_head(-1) + 0.02
def foil_slot(sign):
    wires = []
    n = 8
    for k in range(n):
        t = FOIL["t0"] + (FOIL["t1"] - FOIL["t0"]) * k / (n - 1)
        # inside the head the slot is a straight duct at the depth it has where the ear leaves the head
        _, w, h, zc = ear_geom(max(t, _TH_FOIL))
        o, u, xd, L = ear_frame(sign, t)
        hw = FOIL["halfwidth"] * (1 - 0.3 * max(0, k - 4) / 3)
        pts = []
        for i in range(36):
            phi = 2 * math.pi * i / 36
            v = hw * math.cos(phi)
            frac = min(abs(v) / (w / 2), 0.98)
            zf = zc + h / 2; bb = h * (1 - EAR_FRONT_FRAC)
            zb = (zf - h * EAR_FRONT_FRAC) - bb * math.sqrt(1 - frac ** 2)
            z = zb + FOIL["skin"] + FOIL["thick"] * (0.5 + 0.5 * math.sin(phi))
            pts.append(cq.Vector(o[0] + xd[0] * v, o[1] + xd[1] * v, z))
        wires.append(closed_wire(pts))
    return cq.Workplane("XY").add(cq.Solid.makeLoft(wires, False))
pocket = foil_slot(-1)
back = back.cut(pocket)

# screw tubes + counterbores (M2x14, head floor Z -7.5)
outer_back = back_body
for (hx, hy) in HOLES:
    tube = W(-20).center(hx, hy).circle(2.4).extrude(20 - 0.05).intersect(outer_back)
    back = back.union(tube)
    back = back.cut(W(-25).center(hx, hy).circle(1.15).extrude(30))
    back = back.cut(W(-25).center(hx, hy).circle(2.1).extrude(25 - 7.5))

_kt = W(-20).center(KEYH[0], KEYH[1]).circle(2.6).extrude(20 - 0.05).intersect(outer_back)
back = back.union(_kt).cut(key_bore())
# back-side chamfer: cone cut from the outer skin
_bz = min(v.Z for v in outer_back.intersect(W(-30).center(KEYH[0], KEYH[1]).circle(0.05).extrude(30)).vertices().vals())
back = back.cut(cq.Workplane("XY").add(cq.Solid.makeCone(KEY_HOLE[2] + 0.7, KEY_HOLE[2], 0.7, cq.Vector(KEYH[0], KEYH[1], _bz), cq.Vector(0, 0, 1))))

# insulating plate supports (plate X 3.5-29.5, Y -26.55..-4.95, underside Z -2.655), outside the cell
_ps = None
for (px, py) in ((4.6, -9.5), (4.6, -22.0), (28.4, -9.5), (28.4, -22.0)):
    p = W(-20).center(px, py).circle(0.9).extrude(20 - 2.72)
    _ps = p if _ps is None else _ps.union(p)
back = back.union(_ps.intersect(outer_back))

# battery corner locators (BT1 X 4-29, Y -27..-7, bottom Z -11.55)
loc = None
for (bx, by, sx, sy) in ((6.5, -5.75, -1, 1), (26.5, -5.75, 1, 1), (6.5, -25.75, -1, -1), (26.5, -25.75, 1, -1)):
    ox, oy = bx + sx * 0.45, by + sy * 0.45
    l1 = W(-20).center(ox + sx * 0.4, oy - sy * 2.4).rect(0.8, 5.6).extrude(20 - 5.9)
    l2 = W(-20).center(ox - sx * 2.4, oy + sy * 0.4).rect(5.6, 0.8).extrude(20 - 5.9)
    loc = l1.union(l2) if loc is None else loc.union(l1).union(l2)
back = back.union(loc.intersect(outer_back))

# JP1 access port + curvature-matched plug
JPX, JPY = 31.70, -16.73
port = W(-25).center(JPX, JPY).rect(4.0, 6.6).extrude(24.0 - 4.9).edges("|Z").fillet(1.2)
plug_prism = W(-25).center(JPX, JPY).rect(3.8, 6.4).extrude(24.0 - 4.9).edges("|Z").fillet(1.1)
_zin = max(v.Z for v in inner_dome.intersect(W(-30).center(JPX, JPY).circle(0.05).extrude(30)).vertices().vals())
_zin = min(v.Z for v in inner_dome.intersect(W(-30).center(JPX, JPY).rect(4.0, 6.6).extrude(30)).vertices().vals())
plug = plug_prism.intersect(outer_back).intersect(W(-30).rect(100, 100).extrude(30 + _zin))
back = back.cut(usb_hole).cut(usb_recess)

# paw marker on back of left ear (touch spot)
# "touch here" dimple on the back of the left ear, over the foil slot
_o, _u, _xd, _L = ear_frame(-1, 0.66)
_zb = ear_surface_z(0.66, front=False)
pawc = (cq.Workplane("XY").add(cq.Solid.makeSphere(5.0, angleDegrees1=-90, angleDegrees2=90)).translate((_o[0], _o[1], _zb - 5.0 + 0.35))
        .intersect(W(_zb - 0.8).rect(100, 100).extrude(3)))
# v3.2: no dimple - the foil senses anywhere on the back of the display-left ear

if __name__ == "__main__":
    import sys, os
    out = sys.argv[1] if len(sys.argv) > 1 else "out2"
    os.makedirs(out, exist_ok=True)
    ORANGE = cq.Color(0.80, 0.42, 0.14)
    for name, p in (("Kitty_Front_Shell", front), ("Kitty_Back_Cover", back)):
        v = p.val()
        cq.exporters.export(p, f"{out}/{name}.step")
        cq.exporters.export(p, f"{out}/{name}.stl", tolerance=0.02, angularTolerance=0.1)
        bb = v.BoundingBox()
        print(name, "valid", v.isValid(), "solids", len(p.solids().vals()), "vol", round(v.Volume(), 1),
              "bbox", round(bb.xlen, 2), round(bb.ylen, 2), round(bb.zmin, 2), round(bb.zmax, 2))
    asm = cq.Assembly()
    asm.add(front, name="Front_Shell", color=ORANGE)
    asm.add(back, name="Back_Cover", color=ORANGE)
    asm.export(f"{out}/Kitty_Enclosure.step")
    tb = front.val().fuse(back.val()).BoundingBox()
    print("OVERALL X", round(tb.xlen, 2), "Y", round(tb.ylen, 2), "Z", round(tb.zlen, 2), "| zmin", round(tb.zmin, 2), "zmax", round(tb.zmax, 2))
