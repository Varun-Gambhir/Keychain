"""Kitty keychain enclosure v3 for Keychain Rev H.
Coordinates = Keychain-assembly.step (X right, Y up, front view from +Z)."""
import cadquery as cq

CX, CY = 17.7, -17.5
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
# right side (front view) carries a solid rounded corner for the key-ring hole
right = [(0, 21.6), (8, 21.5), (16.2, 20.6), (21.7, 17.0), (23.2, 9.5), (23.4, 1),
         (23.6, -6), (23.8, -13.0), (23.6, -18.4), (22.3, -21.7), (19.4, -23.0), (13.5, -22.0)]
pts_rel = right + [(0, -21.6)] + [(-x, y) for (x, y) in reversed(half[1:])]
KEY_HOLE = (CX + 20.7, CY - 19.8, 1.7)   # x, y, radius (Z through-hole)
def outline_wire(scale, z):
    p = [(CX + x * scale, CY + y * scale) for x, y in pts_rel]
    return W(z).spline(p, periodic=True, includeCurrent=False).close().wire().val()

def head_prism(z0, z1, scale=1.0):
    p = [(CX + x * scale, CY + y * scale) for x, y in pts_rel]
    return W(z0).spline(p, periodic=True, includeCurrent=False).close().extrude(z1 - z0)

# front part: prism from split to face, big soft front edge
FRONT_SECTIONS = [(Z_SPLIT, 1.0), (2.2, 1.0), (4.3, 0.988), (5.7, 0.962), (6.7, 0.93), (7.3, 0.895), (Z_FRONT, 0.86)]
front_body = cq.Workplane("XY").add(cq.Solid.makeLoft([outline_wire(sc, z) for z, sc in FRONT_SECTIONS], False))

# back part: smooth pillow dome (battery bulge room + premium feel)
def _dome(z_top, depth, scale0, n=2.5, ds=(0, 3, 6, 8.5, 10.5, 12, 13.1, 13.9, 14.4, 14.6)):
    secs = []
    for d in ds:
        dd = min(d, depth - 0.15)
        s = (1 - (dd / depth) ** n) ** (1 / n)
        secs.append((z_top - dd, scale0 * s))
    return secs
BACK_SECTIONS = _dome(-1.0, 15.4, 1.0, n=2.8, ds=(0, 3, 6, 8.5, 10.5, 12, 13.3, 14.2, 14.8, 15.2))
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
    ws = [_offset_section(sc, z + BACK_WALL, BACK_WALL) for z, sc in reversed(BACK_SECTIONS[:-1])]
    ws.append(_offset_section(1.0, 0.5, BACK_WALL))
    return cq.Workplane("XY").add(cq.Solid.makeLoft(ws, False))
back_body = loft(BACK_SECTIONS)

# ---------------- tapered fluffy ears (loft of ellipses along ear axis) ----------------
import math
EAR_BASE = (-12.6, 11.0)      # rel, left ear (front view)
EAR_TIP = (-14.7, 32.8)
#            t     width  thick  z-centre   (thick -> thin away from the face)
EAR_PROF = [(0.00, 19.6, 15.6, -1.9),
            (0.25, 19.3, 14.4, -1.6),
            (0.50, 18.0, 12.0, -1.2),
            (0.68, 16.0, 9.6, -0.8),
            (0.82, 13.4, 7.4, -0.5),
            (0.92, 10.0, 5.4, -0.3),
            (0.975, 6.4, 3.6, -0.2),
            (0.997, 2.4, 1.6, -0.1)]
EAR_PROF = [(t, w*1.32, h*1.12, z) for t,w,h,z in EAR_PROF]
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

SCOOP_PROF = [(0.50, 0.9), (0.58, 1.9), (0.68, 2.5), (0.78, 2.5), (0.87, 2.0), (0.935, 1.2), (0.975, 0.5)]
SCOOP_RIM = 1.0
def ear_scoop(sign):
    """concave front of the ear, curved rim-to-rim (no flat floor)"""
    secs = []
    for t, d in SCOOP_PROF:
        d *= 0.56
        _, w, h, zc = ear_geom(t)
        o, u, xd, L = ear_frame(sign, t)
        a_e = w / 2; bf = h * EAR_FRONT_FRAC; zf = zc + h / 2
        a_t = max(a_e - SCOOP_RIM, 0.8)
        rim_z = (zf - bf) + bf * math.sqrt(max(0.0, 1 - (a_t / a_e) ** 2))
        bz = max(rim_z - (zf - d), 0.5)
        z0 = (zf - d) + bz
        pl = cq.Plane(origin=(o[0], o[1], z0), xDir=(xd[0], xd[1], 0), normal=(u[0], u[1], 0))
        # lower half-ellipse is the bowl; upper part just clears everything in front
        pts = []
        for i in range(48):
            ph = 2 * math.pi * i / 48
            v = a_t * math.cos(ph); sn = math.sin(ph)
            z = z0 + (6.0 if sn > 0 else bz) * sn
            pts.append(cq.Vector(o[0] + xd[0] * v, o[1] + xd[1] * v, z))
        secs.append(closed_wire(pts))
    return cq.Workplane("XY").add(cq.Solid.makeLoft(secs, False)).cut(head_prism(-20, 20))

# ---------------- cavities ----------------
def rrect(x0, x1, y0, y1, r, z0, z1):
    return (W(z0).center((x0 + x1) / 2, (y0 + y1) / 2)
            .rect(x1 - x0, y1 - y0).extrude(z1 - z0).edges("|Z").fillet(r))

BX0, BX1, BY0, BY1 = -0.70 - CL, 36.10 + CL, -35.0 - CL, 0.0 + CL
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
usb_hole = (cq.Workplane("XZ").workplane(offset=34.0).center(USB_X, -1.74)
            .rect(10.2, 4.3).extrude(10).edges("|Y").fillet(1.6))
usb_recess = (cq.Workplane("XZ").workplane(offset=35.0 + 0.25).center(USB_X, -1.74)
              .rect(13.0, 7.4).extrude(8).edges("|Y").fillet(3.0))

HOLES = [(2.50, -3.25), (32.90, -3.25), (32.90, -31.75), (2.50, -31.75)]

def ring(o_in, o_out, z0, z1):
    outer = rrect(BX0 - o_out, BX1 + o_out, BY0 - o_out, BY1 + o_out, 2.55 + o_out, z0, z1)
    inner = rrect(BX0 - o_in, BX1 + o_in, BY0 - o_in, BY1 + o_in, 2.55 + o_in, z0 - 1, z1 + 1)
    return outer.cut(inner)

# ---------------- whole body ----------------
ears = ear_solid(-1).union(ear_solid(+1))
body = front_body.union(back_body).union(ears)
for s in (-1, 1):
    body = body.cut(ear_scoop(s))

# key-ring hole through the solid bottom-right corner of the body (front to back)
key_hole = W(-30).center(KEY_HOLE[0], KEY_HOLE[1]).circle(KEY_HOLE[2]).extrude(60)
body = body.cut(key_hole)
for zz, sgn in ((Z_FRONT, -1), (-40, 1)):
    pass

# ---------------- front shell ----------------
front = body.intersect(W(Z_SPLIT).rect(300, 300).extrude(50))
front = front.cut(board_cav).cut(window).cut(bevel).cut(usb_hole).cut(usb_recess)
for (hx, hy) in HOLES:
    boss = W(4.45).center(hx, hy).circle(2.3).extrude(Z_FWALL_IN - 4.45 + 0.2)
    front = front.union(boss).cut(W(4.0).center(hx, hy).circle(0.85).extrude(7.0 - 4.0))
LIP_C = 0.15
front = front.cut(ring(-0.01, 1.0, Z_SPLIT - 0.1, 0.8))

# ---------------- back cover ----------------
back = body.intersect(W(Z_SPLIT - 50).rect(300, 300).extrude(50))
inner_dome = inner_loft()
back = back.cut(inner_dome).cut(board_cav)
back = back.union(ring(LIP_C, 1.0 - LIP_C, Z_SPLIT - 0.5, 0.6))

# touch pocket in back of LEFT ear (front view) — E1 at (10.2,-4.4)
FOIL = dict(skin=0.9, thick=1.15, halfwidth=3.6, t0=0.18, t1=0.74)
def ear_param(t):
    for a, b in zip(EAR_PROF, EAR_PROF[1:]):
        if a[0] <= t <= b[0]:
            f = (t - a[0]) / (b[0] - a[0])
            return [a[i] + (b[i] - a[i]) * f for i in range(4)]
def foil_slot(sign):
    wires = []
    n = 8
    for k in range(n):
        t = FOIL["t0"] + (FOIL["t1"] - FOIL["t0"]) * k / (n - 1)
        _, w, h, zc = ear_geom(t)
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

# battery corner locators (BT1 X 6.5-26.5, Y -27..-7, bottom Z -7.755)
loc = None
for (bx, by, sx, sy) in ((6.5, -7, -1, 1), (26.5, -7, 1, 1), (6.5, -27, -1, -1), (26.5, -27, 1, -1)):
    ox, oy = bx + sx * 0.45, by + sy * 0.45
    l1 = W(-20).center(ox + sx * 0.4, oy - sy * 2.4).rect(0.8, 5.6).extrude(20 - 6.3)
    l2 = W(-20).center(ox - sx * 2.4, oy + sy * 0.4).rect(5.6, 0.8).extrude(20 - 6.3)
    loc = l1.union(l2) if loc is None else loc.union(l1).union(l2)
back = back.union(loc.intersect(outer_back))

# JP1 access port + curvature-matched plug
JPX, JPY = 31.70, -16.73
port = W(-25).center(JPX, JPY).rect(4.0, 6.6).extrude(24.0 - 4.9).edges("|Z").fillet(1.2)
plug_prism = W(-25).center(JPX, JPY).rect(3.8, 6.4).extrude(24.0 - 4.9).edges("|Z").fillet(1.1)
plug = plug_prism.intersect(outer_back).cut(inner_dome)
back = back.cut(port).cut(usb_hole).cut(usb_recess)

# paw marker on back of left ear (touch spot)
# "touch here" dimple on the back of the left ear, over the foil slot
_o, _u, _xd, _L = ear_frame(-1, 0.66)
_zb = ear_surface_z(0.66, front=False)
pawc = (cq.Workplane("XY").add(cq.Solid.makeSphere(5.0, angleDegrees1=-90, angleDegrees2=90)).translate((_o[0], _o[1], _zb - 5.0 + 0.35))
        .intersect(W(_zb - 0.8).rect(100, 100).extrude(3)))
back = back.cut(pawc)

# Two PCB ears. Slots open at the split. Keep the existing left foil slot.
for cx in (4.9,30.5):
    cavity = rrect(cx-8.52,cx+8.52,-1.55,7.55,0.88,-1.8,1.65)
    tip = W(-1.8).polyline([(cx-7.8,6.4),(cx+7.8,6.4),(cx+3.1,9.95),(cx-3.1,9.95)]).close().extrude(3.45)
    tool = cavity.union(tip)
    front = front.cut(tool)
    back = back.cut(tool)
# left electrode wire passage from case cavity, avoid mounting post
wire_channel = W(-8.0).center(8.25,0.4).rect(3.2,5.6).extrude(7.1)
back = back.cut(wire_channel)
back = cq.Workplane("XY").add(max(back.solids().vals(),key=lambda v:v.Volume()))
if __name__ == "__main__":
    import sys, os
    out = sys.argv[1] if len(sys.argv) > 1 else "out2"
    os.makedirs(out, exist_ok=True)
    for name, p in (("Kitty_Front_Shell", front), ("Kitty_Back_Cover", back), ("Kitty_JP1_Plug", plug)):
        v = p.val()
        cq.exporters.export(p, f"{out}/{name}.step")
        cq.exporters.export(p, f"{out}/{name}.stl", tolerance=0.02, angularTolerance=0.1)
        bb = v.BoundingBox()
        print(name, "valid", v.isValid(), "solids", len(p.solids().vals()), "vol", round(v.Volume(), 1),
              "bbox", round(bb.xlen, 1), round(bb.ylen, 1), round(bb.zmin, 2), round(bb.zmax, 2))
    asm = cq.Assembly()
    asm.add(front, name="Front_Shell", color=cq.Color(0.93, 0.89, 0.82))
    asm.add(back, name="Back_Cover", color=cq.Color(0.85, 0.80, 0.72))
    asm.add(plug, name="JP1_Plug", color=cq.Color(0.95, 0.55, 0.25))
    asm.export(f"{out}/Kitty_Enclosure.step")
