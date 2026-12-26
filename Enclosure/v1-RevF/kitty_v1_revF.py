"""Kitty keychain enclosure for Keychain Rev F.
Coordinates = Keychain-assembly.step (X right, Y up, front view from +Z, board top-left at origin)."""
import cadquery as cq
import math

CX, CY = 17.7, -17.5          # board centre
CL = 0.3                      # clearance around PCB
Z_FRONT = 7.63                # outer face (glass top 5.83 + 0.2 gap + 1.6 wall)
Z_FWALL_IN = 6.03
Z_SPLIT = -1.0
Z_BACK_IN = -11.95            # battery bottom -11.55 + 0.4 (foam pad)
Z_BACK = -13.75
EAR_Z0, EAR_Z1 = -11.6, 5.9

def W(z=0):
    return cq.Workplane("XY").workplane(offset=z)

# ---------------- outline ----------------
half = [(0, 21.6), (8, 21.5), (16.2, 20.6), (21.7, 17.0), (23.2, 9.5), (23.4, 1),
        (23.6, -6), (23.0, -13.0), (20.6, -18.6), (12.6, -21.5)]
pts = half + [(0, -22.0)] + [(-x, y) for (x, y) in reversed(half[1:])]
pts = [(CX + x, CY + y) for x, y in pts]

def head_outline(z0, h):
    return W(z0).spline(pts, periodic=True, includeCurrent=False).close().extrude(h)

head = head_outline(Z_BACK, Z_FRONT - Z_BACK)
head = head.faces(">Z").edges().fillet(5.2).faces("<Z").edges().fillet(5.0)

# ---------------- ears ----------------
def ear_poly(sign):
    tri = [(-6.0, 12.0), (-23.0, 8.0), (-17.0, 31.5)]
    return [(CX + sign * -x if sign < 0 else CX + x, CY + y) for x, y in tri]

def ear_pts(sign):  # sign=-1 left, +1 right (front view)
    tri = [(-4.5, 12.0), (-24.0, 4.0), (-18.6, 33.6)]
    return [(CX + (x if sign < 0 else -x), CY + y) for x, y in tri]

def ear_2d(sign, inset=0.0, z=0):
    r = 4.6
    wp = W(z).polyline(ear_pts(sign)).close().offset2D(-(r + inset)).offset2D(r)
    return wp

def ear_solid(sign):
    e = ear_2d(sign, z=EAR_Z0).extrude(EAR_Z1 - EAR_Z0)
    return e.faces(">Z").edges().fillet(3.4).faces("<Z").edges().fillet(3.4)

body = head.union(ear_solid(-1)).union(ear_solid(+1))

# ---------------- lanyard tab ----------------
TAB_Y = CY + 23.6
tab = (W(-0.6).center(CX, TAB_Y).slot2D(13, 8.4, angle=90).extrude(5.0)
       .edges().fillet(1.4))
tab = tab.cut(W(-5).center(CX, TAB_Y + 2.0).circle(1.9).extrude(15))
body = body.union(tab)

# ---------------- cavity ----------------
def rrect(x0, x1, y0, y1, r, z0, z1):
    return (W(z0).center((x0 + x1) / 2, (y0 + y1) / 2)
            .rect(x1 - x0, y1 - y0).extrude(z1 - z0).edges("|Z").fillet(r))

BX0, BX1, BY0, BY1 = -0.70 - CL, 36.10 + CL, -35.0 - CL, 0.0 + CL
cavity = rrect(BX0, BX1, BY0, BY1, 2.25 + CL, Z_BACK_IN, Z_FWALL_IN)

# display window (active area 29.42 x 14.70 centred 17.70,-15.45)
WX, WY, WW, WH, WR = 17.70, -15.45, 33.0, 17.6, 5.3
def win(w, h, r, z0, z1):
    return W(z0).center(WX, WY).rect(w, h).extrude(z1 - z0).edges("|Z").fillet(r)
window = win(WW, WH, WR, Z_FWALL_IN - 0.1, Z_FRONT + 1)
# soft chamfer on outer edge of window
cham = (cq.Workplane("XY").workplane(offset=Z_FRONT - 0.9).center(WX, WY)
        .rect(WW, WH).vertices().fillet(WR) if False else None)
def rr_wire(w, h, r, z):
    return (cq.Workplane("XY").workplane(offset=z).center(WX, WY)
            .rect(w, h).extrude(0.01).edges("|Z").fillet(r).faces("<Z").wires().val())
bevel = cq.Workplane("XY").add(cq.Solid.makeLoft([rr_wire(WW, WH, WR, Z_FRONT - 0.9),
                                                   rr_wire(WW + 2.4, WH + 2.4, WR + 1.2, Z_FRONT + 0.3)]))

# USB-C: receptacle X 6.2-15.2, Z -4.70..-1.58, face at Y -36.54
USB_X = 10.70
usb_hole = (cq.Workplane("XZ").workplane(offset=34.0).center(USB_X, -3.14)
            .rect(10.2, 4.3).extrude(10).edges("|Y").fillet(1.6))
# plug overmold recess
usb_recess = (cq.Workplane("XZ").workplane(offset=36.54 + 0.35).center(USB_X, -3.14)
              .rect(13.0, 7.4).extrude(8).edges("|Y").fillet(3.0))

# ---------------- front shell ----------------
front = body.intersect(W(Z_SPLIT).rect(200, 200).extrude(50))
front = front.cut(cavity).cut(window).cut(bevel).cut(usb_hole).cut(usb_recess)

# screw bosses H1,H2,H3 -> clamp OLED PCB (top face Z 4.39)
HOLES = [(2.50, -3.25), (32.90, -3.25), (32.90, -31.75)]
for (hx, hy) in HOLES:
    boss = W(4.45).center(hx, hy).circle(2.3).extrude(Z_FWALL_IN - 4.45 + 0.2)
    front = front.union(boss).cut(W(4.0).center(hx, hy).circle(0.85).extrude(7.0 - 4.0))

# rebate for back-cover lip
LIP_C = 0.15
def ring(o_in, o_out, z0, z1):
    outer = rrect(BX0 - o_out, BX1 + o_out, BY0 - o_out, BY1 + o_out, 2.55 + o_out, z0, z1)
    inner = rrect(BX0 - o_in, BX1 + o_in, BY0 - o_in, BY1 + o_in, 2.55 + o_in, z0 - 1, z1 + 1)
    return outer.cut(inner)
front = front.cut(ring(-0.01, 1.0, Z_SPLIT - 0.1, 0.8))

# whiskers (engraved, below the visor)
for s in (-1, 1):
    for (y, ang) in ((-9.6, 8), (-12.0, 0), (-14.4, -8)):
        x = CX + s * 13.0
        g = (W(Z_FRONT - 0.45).center(x, CY + y).slot2D(7.5, 0.8, angle=s * ang).extrude(2))
        front = front.cut(g)

# inner-ear detail on both ear fronts
for s in (-1, 1):
    tri = [(-8.0, 19.0), (-21.0, 14.0), (-17.8, 29.6)]
    p = [(CX + (x if s < 0 else -x), CY + y) for x, y in tri]
    inner = W(EAR_Z1 - 0.6).polyline(p).close().offset2D(-2.6).offset2D(2.6).extrude(2)
    inner = inner.cut(head_outline(-20, 40))
    front = front.cut(inner)

# ---------------- back cover ----------------
back = body.intersect(W(Z_SPLIT - 50).rect(200, 200).extrude(50))
back = back.cut(rrect(BX0, BX1, BY0, BY1, 2.55, Z_BACK_IN, Z_SPLIT + 1))
lip = ring(LIP_C, 1.0 - LIP_C, Z_SPLIT - 0.5, 0.6)
back = back.union(lip)

# touch pocket in LEFT ear (front view) -- E1 at (10.2,-4.4)
pocket = ear_2d(-1, inset=1.3, z=EAR_Z0 + 1.0).extrude(Z_SPLIT - EAR_Z0 + 0.5)
pocket = pocket.intersect(W(-20).center(CX, CY + 40 + 13.0).rect(100, 80).extrude(40))
channel = rrect(5.0, 12.0, -1.0, 4.0, 1.0, EAR_Z0 + 1.0, Z_SPLIT + 0.5)
back = back.cut(pocket)

# screw tubes from back: counterbore head Ø4.2 to Z -9, clearance Ø2.3
for (hx, hy) in HOLES:
    tube = W(Z_BACK_IN - 0.1).center(hx, hy).circle(2.3).extrude(-0.05 - Z_BACK_IN + 0.1)
    back = back.union(tube)
    back = back.cut(W(Z_BACK - 1).center(hx, hy).circle(1.15).extrude(20))
    back = back.cut(W(Z_BACK - 1).center(hx, hy).circle(2.1).extrude(-9.0 - Z_BACK + 1))

# battery corner locators (BT1 X 4-29, Y -27..-7)
for (bx, by, sx, sy) in ((4, -7, -1, 1), (29, -7, 1, 1), (4, -27, -1, -1), (29, -27, 1, -1)):
    ox, oy = bx + sx * 0.4, by + sy * 0.4
    leg1 = W(Z_BACK_IN - 0.1).center(ox + sx * 0.4, oy - sy * 2.2).rect(0.8, 5.2).extrude(2.6)
    leg2 = W(Z_BACK_IN - 0.1).center(ox - sx * 2.2, oy + sy * 0.4).rect(5.2, 0.8).extrude(2.6)
    back = back.union(leg1).union(leg2)

# JP1 (RUN jumper) access port X 30.43-32.97, Y -19.27..-14.19
JPX, JPY = 31.70, -16.73
jp_port = W(Z_BACK - 1).center(JPX, JPY).rect(4.0, 6.6).extrude(5).edges("|Z").fillet(1.2)
back = back.cut(jp_port)
back = back.cut(usb_hole).cut(usb_recess)

# paw-print touch marker on back of left ear (0.4 deep)
EPX, EPY = CX - 16.4, CY + 22.0
paw = W(EAR_Z0 - 1).center(EPX, EPY - 1.2).ellipse(2.3, 1.9).extrude(1.4)
for dx, dy in ((-2.6, 1.6), (0, 2.9), (2.6, 1.6)):
    paw = paw.union(W(EAR_Z0 - 1).center(EPX - dx, EPY + dy).circle(0.95).extrude(1.4))
back = back.cut(paw)

# JP1 plug (separate part), printed flat
plug = (W(0).rect(3.8, 6.4).extrude(1.8).edges("|Z").fillet(1.1)
        .faces(">Z").workplane().rect(5.0, 7.6).extrude(0.0001) if False else
        W(0).rect(3.8, 6.4).extrude(1.8).edges("|Z").fillet(1.1)
        .faces(">Z").edges().chamfer(0.3))
plug = plug.translate((JPX, JPY, Z_BACK))

if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "out"
    import os; os.makedirs(out, exist_ok=True)
    for name, p in (("Kitty_Front_Shell", front), ("Kitty_Back_Cover", back), ("Kitty_JP1_Plug", plug)):
        cq.exporters.export(p, f"{out}/{name}.step")
        cq.exporters.export(p, f"{out}/{name}.stl", tolerance=0.02, angularTolerance=0.1)
        print(name, "valid", p.val().isValid(), "vol", round(p.val().Volume(), 1), p.val().BoundingBox().__dict__ if False else "")
    asm = cq.Assembly()
    asm.add(front, name="Front_Shell", color=cq.Color(0.93, 0.89, 0.82))
    asm.add(back, name="Back_Cover", color=cq.Color(0.85, 0.80, 0.72))
    asm.add(plug, name="JP1_Plug", color=cq.Color(0.95, 0.55, 0.25))
    asm.save(f"{out}/Kitty_Enclosure.step")
