"""WRAITH (Stealth) keychain enclosure v1.1 - multicolour inlays, no paint.
Stealth v1.0 for Keychain Rev W (APL502030 20 x 30 x 5 cell; USB/switch as Rev Q).
Coordinates = RevP-with-button.step (X right, Y up, front view from +Z, mm)."""
import cadquery as cq
import math

CX, CY = 17.7, -20.5            # board centre
CL = 0.3
Z_FRONT = 7.13                  # glass top 5.83 + 0.1 gap + 1.2 wall
Z_FWALL_IN = 5.93
Z_SPLIT = -1.0                  # same split as the Button-N cap axis
Z_BACK = -9.55                  # cell bottom -7.75, 0.6 mm swell room, 1.2 mm floor
Z_FLOOR = -8.35

def W(z=0):
    return cq.Workplane("XY").workplane(offset=z)

# ---------------- outline: faceted octagon (Stealth) ----------------
OUT = [(-15, 26.5), (15, 26.5), (25, 16.5), (25, -14), (19.5, -22.2), (-19.5, -22.2), (-25, -14), (-25, 16.5)]
HW = 25.0
def outline_face(z=0.0):
    pts = [cq.Vector(CX + x, CY + y, z) for x, y in OUT]
    f = cq.Face.makeFromWires(cq.Wire.makePolygon(pts, close=True))
    return f.fillet2D(0.8, f.Vertices())

def prism(z0, z1):
    return cq.Workplane("XY").add(cq.Solid.extrudeLinear(outline_face(z0), cq.Vector(0, 0, z1 - z0)))

body = prism(Z_BACK, Z_FRONT)

# facet planes: (crease point rel, outward unit normal, run, drop)
_s2 = 1 / math.sqrt(2)
_nb = (0.8308, 0.5567)
def _corner(p, n, off=2.3):
    return ((p[0] - n[0] * off, p[1] - n[1] * off), n, off)
FACETS = [((-19.6, 0), (-1, 0), 5.4), ((19.6, 0), (1, 0), 5.4), ((0, 21.6), (0, 1), 4.9), ((0, -20.95), (0, -1), 1.25),
          _corner((-25, 16.5), (-_s2, _s2)), _corner((25, 16.5), (_s2, _s2)),
          _corner((-25, -14), (-_nb[0], -_nb[1])), _corner((25, -14), (_nb[0], -_nb[1]))]
D_FRONT, D_BACK = 1.8, 1.6
def _drop(i, D):
    return 0.5 if i == 3 else D

def halfspace(p0, n, slope, top):
    """remove material above (top=True) / below a plane through the crease line, sloping down/up outward"""
    N = cq.Vector(slope * n[0], slope * n[1], 1).normalized() if top else cq.Vector(-slope * n[0], -slope * n[1], 1).normalized()
    box = cq.Solid.makeBox(300, 300, 60, cq.Vector(-150, -150, 0 if top else -60))
    z = cq.Vector(0, 0, 1)
    ang = math.degrees(math.acos(max(-1, min(1, N.dot(z)))))
    ax = z.cross(N)
    if ax.Length > 1e-9:
        box = box.rotate(cq.Vector(0, 0, 0), ax, ang)
    return box.translate(cq.Vector(p0[0], p0[1], p0[2]))

for i, (p, n, R) in enumerate(FACETS):
    P = (CX + p[0], CY + p[1])
    body = body.cut(cq.Workplane("XY").add(halfspace((P[0], P[1], Z_FRONT), n, _drop(i, D_FRONT) / R, True)))
    body = body.cut(cq.Workplane("XY").add(halfspace((P[0], P[1], Z_BACK), n, _drop(i, D_BACK) / R, False)))

def z_front_at(x, y):
    z = Z_FRONT
    for i, (p, n, R) in enumerate(FACETS):
        d = (x - CX - p[0]) * n[0] + (y - CY - p[1]) * n[1]
        if d > 0: z = min(z, Z_FRONT - _drop(i, D_FRONT) / R * d)
    return z
def z_back_at(x, y):
    z = Z_BACK
    for i, (p, n, R) in enumerate(FACETS):
        d = (x - CX - p[0]) * n[0] + (y - CY - p[1]) * n[1]
        if d > 0: z = max(z, Z_BACK + _drop(i, D_BACK) / R * d)
    return z

# steel brow chevron (engraved 0.5, silver paint fill) + ice chin chevron + panel lines
BROW = [(-17.5, 19.5), (0, 17.6), (17.5, 19.5), (15.5, 17.6), (0, 16.4), (-15.5, 17.6)]
brow_cut = W(Z_FRONT - 0.4).polyline([(CX + x, CY + y) for x, y in BROW]).close().extrude(2)
def groove(pts, w, depth):
    g = None
    for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0); ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
        seg = (W(Z_FRONT - depth).center(CX + (x0 + x1) / 2, CY + (y0 + y1) / 2).rect(L + w, w).extrude(2)
               .rotate((CX + (x0 + x1) / 2, CY + (y0 + y1) / 2, 0), (CX + (x0 + x1) / 2, CY + (y0 + y1) / 2, 1), ang))
        g = seg if g is None else g.union(seg)
    return g
chevron = groove([(-3.5, -15.0), (0, -18.5), (3.5, -15.0)], 0.9, 0.4)
panels = groove([(-18.6, -10.2), (-13.0, -19.8)], 0.4, 0.35).union(groove([(18.6, -10.2), (13.0, -19.8)], 0.4, 0.35))
body0 = body
INL_BROW = body0.intersect(brow_cut)
INL_CHEV = body0.intersect(chevron)
body = body.cut(brow_cut).cut(chevron).cut(panels)
ticks = brow_cut   # (render helper compatibility)

# ---------------- cavities ----------------
def rrect(x0, x1, y0, y1, r, z0, z1):
    return (W(z0).center((x0 + x1) / 2, (y0 + y1) / 2)
            .rect(x1 - x0, y1 - y0).extrude(z1 - z0).edges("|Z").fillet(r))

BX0, BX1, BY0, BY1 = -0.70 - CL, 36.10 + CL, -41.0 - 0.15, 0.0 + CL
board_cav = rrect(BX0, BX1, BY0, BY1, 2.55, -5.4, Z_FWALL_IN).union(
    rrect(5.3, 27.7, -33.7, -1.3, 1.5, Z_FLOOR, -5.0))     # deep only under the 20 x 30 cell

# display window: glass X 0.45..34.95, Y -29..-6
GX0, GX1, GY0, GY1 = 0.45, 34.95, -29.0, -6.0
WIN_M = 0.35
WX, WY = (GX0 + GX1) / 2, (GY0 + GY1) / 2
WW, WH, WR = GX1 - GX0 - 2 * WIN_M, GY1 - GY0 - 2 * WIN_M, 1.2
window = W(Z_FWALL_IN - 0.1).center(WX, WY).rect(WW, WH).extrude(4).edges("|Z").fillet(WR)

# bevelled window (no light frame on Stealth)
bevel = cq.Workplane("XY").add(cq.Solid.makeLoft([
    W(Z_FRONT - 0.6).center(WX, WY).rect(WW, WH).extrude(0.01).edges("|Z").fillet(WR).faces("<Z").wires().val(),
    W(Z_FRONT + 0.02).center(WX, WY).rect(WW + 1.4, WH + 1.4).extrude(0.01).edges("|Z").fillet(WR + 0.7).faces("<Z").wires().val()]))

# USB-C (Rev Q: J2 USB4125 shell X 6.23..15.17, Y -42.0..-35.2, Z -3.35..0.92)
USB_X, USB_Z = 10.70, -1.215
USB_FACE = -42.0
REC_W, REC_H = 13.2, 7.4                    # cable overmould recess (12.35 x 6.5 plug envelope + ~0.4)
usb_hole = (cq.Workplane("XZ").workplane(offset=-(USB_FACE - 0.05)).center(USB_X, USB_Z)
            .rect(REC_W, REC_H).extrude(12).edges("|Y").fillet(3.2))

# wake button: Button-N cap (flange X 39.03..40.22, stem 8 x 4.4 from 40.22 to 44.5), centre Y -15.45, Z -1
BTN_Y, BTN_Z = -15.45, -1.0
X_WALL_IN = 40.25
btn_pocket = rrect(BX1 - 0.1, X_WALL_IN, BTN_Y - 5.35, BTN_Y + 5.35, 0.3, -4.85, 2.35)
# stadium slot matching the cap stem (8 x 4.4, r 2.2) + 0.15 clearance
btn_slot = (cq.Workplane("YZ").workplane(offset=X_WALL_IN - 0.05).center(BTN_Y, BTN_Z)
            .slot2D(8.3, 4.7, angle=0).extrude(12))
# raised stadium collar around the button (guards it, follows the cap shape)
COL_W, COL_H, COL_T = 11.3, 7.7, 1.0          # outer size, height above the side wall
guards = (cq.Workplane("YZ").workplane(offset=CX + HW - 0.5).center(BTN_Y, BTN_Z)
          .slot2D(COL_W, COL_H, angle=0).extrude(COL_T + 0.5))
guards = guards.faces(">X").edges().fillet(0.6)
_mouth = cq.Workplane("XY").add(cq.Solid.makeLoft([
    cq.Workplane("YZ").workplane(offset=CX + HW + COL_T - 0.45).center(BTN_Y, BTN_Z).slot2D(8.3, 4.7).wires().val(),
    cq.Workplane("YZ").workplane(offset=CX + HW + COL_T + 0.01).center(BTN_Y, BTN_Z).slot2D(9.3, 5.7).wires().val()]))

# USB-C inner wall: 1.55 mm thick, outer face flush with the port face, hugging the receptacle shell
# (+0.25 mm) so the board edge / cavity is hidden from the cable opening.
SH_Y0, SH_Y1 = USB_FACE - 0.05, -40.5
shroud = cq.Workplane("XY").add(cq.Solid.makeBox(16.4, SH_Y1 - SH_Y0, 8.6, cq.Vector(USB_X - 8.2, SH_Y0, -5.4)))
_rc = (cq.Workplane("XZ").workplane(offset=-(SH_Y1 + 1)).center((6.23 + 15.17) / 2, (-3.35 + 0.92) / 2)
       .rect(15.17 - 6.23 + 0.5, 0.92 + 3.35 + 0.5).extrude(SH_Y1 - SH_Y0 + 2).edges("|Y").fillet(0.5))
shroud = shroud.cut(_rc)
# behind the board edge keep clear of the PCB (Z 0..1.11) by 0.1 mm
shroud = shroud.cut(cq.Workplane("XY").add(cq.Solid.makeBox(40, 5, 1.31, cq.Vector(-2, -41.1, -0.1))))
shroud = shroud.cut(usb_hole)
Z_SH_SPLIT = 0.8                           # above the front rebate / back lip band

# ---------------- screws (H1..H4) and key ring eyelet ----------------
HOLES = [(2.50, -3.25), (32.90, -3.25), (32.90, -31.75), (2.50, -31.75)]   # H3 bottom-right: nylon (antenna side)
KEY = (6.0, 3.4, 1.35)                                                     # eyelet in the top band, left of centre

def ring(o_in, o_out, z0, z1):
    outer = rrect(BX0 - o_out, BX1 + o_out, BY0 - o_out, BY1 + o_out, 2.55 + o_out, z0, z1)
    inner = rrect(BX0 - o_in, BX1 + o_in, BY0 - o_in, BY1 + o_in, 2.55 + o_in, z0 - 1, z1 + 1)
    return outer.cut(inner)

body = body.union(guards)
key_bore = W(-40).center(KEY[0], KEY[1]).circle(KEY[2]).extrude(80)
def cone(z, up):
    d = cq.Vector(0, 0, 1 if up else -1)
    return cq.Workplane("XY").add(cq.Solid.makeCone(KEY[2] + 0.7, KEY[2], 0.7, cq.Vector(KEY[0], KEY[1], z), d))

# ---------------- front shell ----------------
front = body.intersect(W(Z_SPLIT).rect(300, 300).extrude(50))
front = front.cut(board_cav).cut(window).cut(bevel).cut(usb_hole)
for (hx, hy) in HOLES:
    boss = W(4.45).center(hx, hy).circle(2.3).extrude(Z_FWALL_IN - 4.45 + 0.2)
    front = front.union(boss).cut(W(4.0).center(hx, hy).circle(0.85).extrude(2.4))
front = front.cut(key_bore).cut(cone(z_front_at(KEY[0], KEY[1]) + 0.05, False))
LIP_C = 0.15
REB = 0.7
front = front.cut(ring(-0.01, REB, Z_SPLIT - 0.1, 0.8))
front = front.cut(btn_pocket).cut(btn_slot).cut(_mouth)
front = front.cut(_rc)
front = front.union(shroud.intersect(W(Z_SH_SPLIT).rect(300, 300).extrude(50)))

# ---------------- back cover ----------------
back = body.intersect(W(Z_SPLIT - 50).rect(300, 300).extrude(50))
back = back.cut(board_cav)
back = back.union(ring(LIP_C, 0.7 - LIP_C, Z_SPLIT - 0.5, 0.6))
for (hx, hy) in HOLES:
    tube = W(Z_FLOOR - 0.5).center(hx, hy).circle(2.4).extrude(-0.05 - (Z_FLOOR - 0.5))
    back = back.union(tube)
    back = back.cut(W(-25).center(hx, hy).circle(1.15).extrude(30))
    back = back.cut(W(-25).center(hx, hy).circle(2.1).extrude(25 - 8.0))
# battery corner locators (Rev W cell X 6.5-26.5, Y -32.5..-2.5)
for (bx, by, sx, sy) in ((6.5, -2.5, -1, 1), (26.5, -2.5, 1, 1), (6.5, -32.5, -1, -1), (26.5, -32.5, 1, -1)):
    ox, oy = bx + sx * 0.45, by + sy * 0.45
    l1 = W(Z_FLOOR - 0.5).center(ox + sx * 0.4, oy - sy * 2.4).rect(0.8, 5.6).extrude(-5.9 - (Z_FLOOR - 0.5))
    l2 = W(Z_FLOOR - 0.5).center(ox - sx * 2.4, oy + sy * 0.4).rect(5.6, 0.8).extrude(-5.9 - (Z_FLOOR - 0.5))
    back = back.union(l1).union(l2)
back = back.cut(usb_hole).cut(btn_pocket).cut(btn_slot).cut(_mouth)
back = back.cut(key_bore).cut(cone(z_back_at(KEY[0], KEY[1]) - 0.05, True))
back = back.cut(_rc)
back = back.union(shroud.intersect(W(Z_SH_SPLIT - 50).rect(300, 300).extrude(50)).cut(front))
# back plate: product name + two rails as flush multicolour inlays (0.4 mm = 2 layers @0.2)
NAME = "WRAITH"
INL_D = 0.4
_pl = cq.Plane(origin=(CX, CY - 3.0, Z_BACK), xDir=(-1, 0, 0), normal=(0, 0, -1))
name_v = cq.Workplane(_pl).text(NAME, 6.0, -INL_D, kind="bold", halign="center", valign="center")
rails_v = None
for dy in (6.8, -8.2):
    r = cq.Workplane(_pl).center(0, -dy).rect(22, 0.9).extrude(-INL_D)
    rails_v = r if rails_v is None else rails_v.union(r)
INL_NAME = back.intersect(name_v)
INL_RAILS = back.intersect(rails_v)
back = back.cut(name_v).cut(rails_v)
parts = {"Wraith_Front_Shell": front, "Wraith_Back_Cover": back, "Inlay_Brow_Silver": INL_BROW, "Inlay_Chevron_Ice": INL_CHEV, "Inlay_Name_Silver": INL_NAME, "Inlay_Rails_Ice": INL_RAILS}
light_frame = light_bar = None

if __name__ == "__main__":
    import sys, os
    out = sys.argv[1] if len(sys.argv) > 1 else "hud_out"
    os.makedirs(out, exist_ok=True)
    for name, p in parts.items():
        v = p.val()
        cq.exporters.export(p, f"{out}/{name}.step")
        cq.exporters.export(p, f"{out}/{name}.stl", tolerance=0.01, angularTolerance=0.1)
        bb = v.BoundingBox()
        print(name, "valid", v.isValid(), "solids", len(p.solids().vals()), "vol", round(v.Volume(), 1),
              "bbox", round(bb.xmin, 2), round(bb.xmax, 2), round(bb.ymin, 2), round(bb.ymax, 2), round(bb.zmin, 2), round(bb.zmax, 2))
    asm = cq.Assembly()
    cols = {"Wraith_Front_Shell": cq.Color(0.12, 0.12, 0.13), "Wraith_Back_Cover": cq.Color(0.12, 0.12, 0.13), "Inlay_Brow_Silver": cq.Color(0.75, 0.76, 0.78), "Inlay_Name_Silver": cq.Color(0.75, 0.76, 0.78), "Inlay_Chevron_Ice": cq.Color(0.55, 0.85, 1.0), "Inlay_Rails_Ice": cq.Color(0.55, 0.85, 1.0)}
    for name, p in parts.items():
        asm.add(p, name=name, color=cols[name])
    asm.export(f"{out}/Wraith_Enclosure.step")
    tb = front.val().fuse(back.val()).BoundingBox()
    print("OVERALL X", round(tb.xlen, 2), "Y", round(tb.ylen, 2), "Z", round(tb.zlen, 2))
