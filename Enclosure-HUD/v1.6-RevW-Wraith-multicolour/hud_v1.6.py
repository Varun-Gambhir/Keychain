"""WRAITH HUD keychain enclosure v1.6 (slim, multicolour inlays). From HUD v1.5 (slim) for Keychain Rev W (APL502030 20 x 30 x 5 cell; USB/switch as Rev Q).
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

# ---------------- outline: 50 wide, rounded top corners, chamfered chin ----------------
HW, TOP, BOT, YCH, XCH = 25.0, 26.0, -22.2, -16.2, 20.0   # bottom face at Y -42.7
R_TOP, R_CH = 6.0, 3.4
def outline_face(inset=0.0, z=0.0):
    hw, top, bot = HW - inset, TOP - inset, BOT + inset
    k = inset * math.tan(math.radians(22.5))          # keep the chamfer parallel when insetting
    pts = [(-hw, top), (hw, top), (hw, YCH + k), (XCH + k, bot), (-XCH - k, bot), (-hw, YCH + k)]
    pts = [cq.Vector(CX + x, CY + y, z) for x, y in pts]
    f = cq.Face.makeFromWires(cq.Wire.makePolygon(pts, close=True))
    vt = [v for v in f.Vertices() if v.Y > CY + 0]
    f = f.fillet2D(max(0.5, R_TOP - inset), vt)
    vb = [v for v in f.Vertices() if v.Y < CY - 10 and abs(v.Y - (CY + YCH + k)) < 1e-3 or abs(v.Y - (CY + bot)) < 1e-3]
    vb = [v for v in f.Vertices() if v.Y < CY - 10]
    return f.fillet2D(R_CH, vb)

def prism(z0, z1, inset=0.0):
    return cq.Workplane("XY").add(cq.Solid.extrudeLinear(outline_face(inset, z0), cq.Vector(0, 0, z1 - z0)))

C_FRONT, C_BACK = 1.3, 2.8
body = prism(Z_BACK, Z_FRONT)
body = body.faces(">Z").edges().chamfer(C_FRONT)
body = body.faces("<Z").edges().chamfer(C_BACK)

# raised visor brow (top band) with a 45 deg step, and a brow tick scale
BROW_Y = CY + 18.2               # brow lower edge (abs Y)
BROW_H = 0.0
brow_line = W(Z_FRONT - 0.3).center(CX, BROW_Y).rect(2 * (HW - C_FRONT - 1.0), 0.5).extrude(1)
body = body.cut(brow_line)                     # visor line (flush brow)
ticks = None
for i in range(13):
    L = 1.9 if i % 2 == 0 else 1.1
    x = CX - 15.0 + i * 2.5
    t = W(Z_FRONT + BROW_H - 0.4).center(x, CY + 23.0 - L / 2).rect(0.6, L).extrude(2)
    ticks = t if ticks is None else ticks.union(t)
# centre index notch on the tick scale
ticks = ticks.union(W(Z_FRONT + BROW_H - 0.4).center(CX, CY + 20.3).polygon(3, 1.6).extrude(2).rotate((CX, CY + 20.3, 0), (CX, CY + 20.3, 1), 30))
INL_TICKS = body.intersect(ticks)
body = body.cut(ticks)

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

# light frame insert (translucent) around the window
FR_W, FR_H, FR_R, FR_D = 37.6, 26.2, 4.2, 0.6         # pocket
FR_CL = 0.0
fr_pocket = W(Z_FRONT - FR_D).center(WX, WY).rect(FR_W, FR_H).extrude(3).edges("|Z").fillet(FR_R)
light_frame = (W(Z_FRONT - FR_D).center(WX, WY).rect(FR_W - 2 * FR_CL, FR_H - 2 * FR_CL).extrude(FR_D)
               .edges("|Z").fillet(FR_R - FR_CL))
light_frame = light_frame.intersect(body)
light_frame = light_frame.cut(window)
light_frame = light_frame.faces(">Z").edges("not(%LINE or %CIRCLE)").chamfer(0.2) if False else light_frame
_lfi = (cq.Workplane("XY").add(cq.Solid.makeLoft([
    W(Z_FRONT - 0.35).center(WX, WY).rect(WW, WH).extrude(0.01).edges("|Z").fillet(WR).faces("<Z").wires().val(),
    W(Z_FRONT + 0.01).center(WX, WY).rect(WW + 0.8, WH + 0.8).extrude(0.01).edges("|Z").fillet(WR + 0.4).faces("<Z").wires().val()])))
light_frame = light_frame.cut(_lfi)

# chin: four swept vents + a light bar (translucent insert)
def vent(sign, y, x0, x1, dx):
    pts = [(x0, y + 1.0), (x1, y + 1.0), (x1 - dx, y - 1.0), (x0, y - 1.0)]
    pts = [(CX + sign * a, b) for a, b in pts]
    return W(Z_FRONT - 0.6).polyline(pts).close().extrude(2)
vents = None
for s in (-1, 1):
    for (y, x0, x1, dx) in ((CY - 13.5, 3.2, 13.6, 2.0), (CY - 17.3, 3.2, 11.6, 2.0)):
        v = vent(s, y, x0, x1, dx).edges("|Z").fillet(0.3)
        vents = v if vents is None else vents.union(v)
BAR = (2.4, 6.4, 0.6)
bar_pocket = W(Z_FRONT - BAR[2]).center(CX, CY - 15.4).slot2D(BAR[1], BAR[0], angle=90).extrude(3)
light_bar = W(Z_FRONT - BAR[2]).center(CX, CY - 15.4).slot2D(BAR[1], BAR[0], angle=90).extrude(BAR[2])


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
KEY = (-3.0, 2.0, 1.35)                                                    # top-left corner eyelet, outside the board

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
front = front.cut(board_cav).cut(window).cut(fr_pocket).cut(vents).cut(bar_pocket).cut(usb_hole)
for (hx, hy) in HOLES:
    boss = W(4.45).center(hx, hy).circle(2.3).extrude(Z_FWALL_IN - 4.45 + 0.2)
    front = front.union(boss).cut(W(4.0).center(hx, hy).circle(0.85).extrude(2.4))
front = front.cut(key_bore).cut(cone(Z_FRONT, False))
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
back = back.cut(key_bore).cut(cone(Z_BACK, True))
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
INL_TICKS = INL_TICKS.intersect(W(Z_SPLIT).rect(300, 300).extrude(50))
parts = {"HUD_Front_Shell": front, "HUD_Back_Cover": back, "Inlay_Light_Frame_Ice": light_frame, "Inlay_Light_Bar_Ice": light_bar, "Inlay_Ticks_Silver": INL_TICKS, "Inlay_Name_Silver": INL_NAME, "Inlay_Rails_Ice": INL_RAILS}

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
    S, I, K = cq.Color(0.75, 0.76, 0.78), cq.Color(0.24, 0.72, 1.0), cq.Color(0.12, 0.12, 0.13)
    cols = {"HUD_Front_Shell": K, "HUD_Back_Cover": K, "Inlay_Light_Frame_Ice": I, "Inlay_Light_Bar_Ice": I,
            "Inlay_Ticks_Silver": S, "Inlay_Name_Silver": S, "Inlay_Rails_Ice": I}
    for name, p in parts.items():
        asm.add(p, name=name, color=cols[name])
    asm.export(f"{out}/HUD_Enclosure.step")
    tb = front.val().fuse(back.val()).BoundingBox()
    print("OVERALL X", round(tb.xlen, 2), "Y", round(tb.ylen, 2), "Z", round(tb.zlen, 2))
