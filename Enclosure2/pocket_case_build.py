# Pocket keychain case - parametric build script for Blender (units: millimetres)
# Coordinates are board-centred: X right, Y up, Z toward the viewer (display side).
# Origin = centre of the main PCB outline, Z=0 = back face of the main PCB.
#   board-centred = STEP coords shifted by (-17.7, +20.5, 0)
import bpy, bmesh, math
from mathutils import Vector, Matrix

P = dict(
    # ---- body outline (rounded rectangle) -------------------------------
    W=25.0,            # half width
    T=26.5,            # top edge  (y = +T)
    B=22.9,            # bottom edge (y = -B)
    Rt=14.5, Rb=9.5,  # top / bottom corner radii
    zs=-1.0,           # parting plane between front and back shell
    fa=6.0, fb=9.0,    # front edge rounding: in-plane extent, height  -> front face z = zs+fb
    ba=6.2, bb=10.6229, bt=math.radians(60.0),  # back edge: truncated ellipse -> back face z = zs-9.2
    wall=1.8,
    # ---- electronics (from STEP) -----------------------------------------
    holes=[(-15.2, 17.25), (15.2, 17.25), (-15.2, -11.25), (15.2, -11.25)],
    pcb_hw=18.4, pcb_hh=20.5, pcb_t=1.11,
    oled_top=4.395, glass_top=5.835,
    act=(-14.71, -2.3, 14.71, 12.4),      # OLED active area x0,y0,x1,y1
    usb_x=-7.0, usb_z=-1.765,
    insul=(-14.2, -6.05, 11.8, 15.55, -2.655, -2.355),
    # ---- features --------------------------------------------------------
    boss_od=5.0, pilot_d=1.7, boss_tip=4.55, pilot_top=7.4,
    post_od=5.0, post_od_low=7.0, post_step=-2.2, post_top=-0.1,
    cbore_d=4.6, seat_z=-2.9, clr_d=2.4,
    vis_hw=18.0, vis_hh=9.6, vis_r=5.6, vis_t=1.1, vis_floor=7.0, vis_clr=0.15, ledge=1.1,
    win_margin=0.3, win_r=0.8,
    usb_w=14.0, usb_h=8.0,
    lip_y=-7.3, pocket_t=1.2, pocket_gap=0.15,
    paw_x=12.5, paw_y=-7.55, paw_hw=3.5, paw_hh=2.6, paw_h=2.9, paw_clr=0.15,
    btn_y=5.05, btn_hw=4.0, btn_hh=2.2, btn_clr=0.15, btn_out=1.8,
    ear_ang=66.0, ear_r=4.6, ear_rz=4.2, ear_in=1.0,
    lug_ang=162.0, lug_hw=5.5, lug_len=9.0, lug_t=5.0,
    tongue_clr=0.15, tongue_t=1.0, tongue_h=1.5,
    tab_clr=0.2,
    spacer_h=2.0, spacer_od=5.0, spacer_id=3.2,
)
P['face_z'] = P['zs'] + P['fb']
P['back_z'] = P['zs'] - P['bb'] * math.sin(P['bt'])
P['ceil_z'] = P['face_z'] - P['wall']
P['floor_z'] = P['back_z'] + P['wall']
P['act_c'] = ((P['act'][0] + P['act'][2]) / 2, (P['act'][1] + P['act'][3]) / 2)

ARC_SEG = 40      # segments per 90 degree outline corner
PROF_SEG = 28     # segments on the edge rounding profile
SOLVER = 'EXACT'

# ------------------------------------------------------------------ helpers
def tmp_coll():
    c = bpy.data.collections.get('_tmp')
    if c is None:
        c = bpy.data.collections.new('_tmp')
        bpy.context.scene.collection.children.link(c)
    return c

def obj_from_bm(bm, name='tmp'):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    tmp_coll().objects.link(ob)
    return ob

def kill(*obs):
    for ob in obs:
        if ob is None:
            continue
        me = ob.data
        bpy.data.objects.remove(ob, do_unlink=True)
        if me.users == 0:
            bpy.data.meshes.remove(me)

def dup(ob, name=None):
    o2 = ob.copy(); o2.data = ob.data.copy()
    if name: o2.name = name
    tmp_coll().objects.link(o2)
    return o2

def cleanup(ob, weld=1e-5, degen=1e-6):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=weld)
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=degen)
    loose = [v for v in bm.verts if not v.link_faces]
    if loose:
        bmesh.ops.delete(bm, geom=loose, context='VERTS')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data); bm.free(); ob.data.update()

def boolean(ob, others, op, consume=True):
    """Apply exact boolean(s) of `others` onto `ob` in place."""
    if not isinstance(others, (list, tuple)):
        others = [others]
    for o in others:
        m = ob.modifiers.new('b', 'BOOLEAN')
        m.operation = op; m.object = o; m.solver = SOLVER
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear()
    old = ob.data; ob.data = me
    bpy.data.meshes.remove(old)
    cleanup(ob)
    if consume:
        kill(*others)
    return ob

def union(ob, others, consume=True): return boolean(ob, others, 'UNION', consume)
def cut(ob, others, consume=True): return boolean(ob, others, 'DIFFERENCE', consume)
def isect(ob, others, consume=True): return boolean(ob, others, 'INTERSECT', consume)

def loft(rings, name='loft', M=None):
    """rings: list of (list_of_xy, z). All rings same point count, CCW. Capped both ends."""
    bm = bmesh.new()
    vr = []
    for pts, z in rings:
        vr.append([bm.verts.new((p[0], p[1], z)) for p in pts])
    n = len(vr[0])
    for a, b in zip(vr[:-1], vr[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(list(reversed(vr[0])))
    bm.faces.new(vr[-1])
    if M is not None:
        bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
    return obj_from_bm(bm, name)

def rrect(cx, cy, hw, hh, r, seg=16):
    r = max(min(r, hw, hh), 1e-4)
    pts = []
    for (sx, sy, a0) in ((1, -1, -90), (1, 1, 0), (-1, 1, 90), (-1, -1, 180)):
        ccx, ccy = cx + sx * (hw - r), cy + sy * (hh - r)
        for k in range(seg + 1):
            a = math.radians(a0 + 90.0 * k / seg)
            pts.append((ccx + r * math.cos(a), ccy + r * math.sin(a)))
    return pts

def circle(cx, cy, r, n=48):
    return [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]

def prism(pts, z0, z1, name='prism', M=None):
    return loft([(pts, z0), (pts, z1)], name, M)

def box(x0, x1, y0, y1, z0, z1, name='box'):
    return prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1, name)

def cyl(cx, cy, r, z0, z1, n=48, name='cyl'):
    return prism(circle(cx, cy, r, n), z0, z1, name)

def ellipsoid(c, rx, ry, rz, name='ell'):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=20, radius=1.0)
    bmesh.ops.transform(bm, matrix=Matrix.Translation(c) @ Matrix.Diagonal((rx, ry, rz, 1.0)), verts=bm.verts)
    return obj_from_bm(bm, name)

# ------------------------------------------------------------- body pillow
def outline():
    """Body outline as list of (point, outward normal), CCW."""
    W, T, B, Rt, Rb = P['W'], P['T'], P['B'], P['Rt'], P['Rb']
    out = []
    def arc(cx, cy, R, a0):
        for k in range(ARC_SEG + 1):
            a = math.radians(a0 + 90.0 * k / ARC_SEG)
            n = (math.cos(a), math.sin(a))
            out.append(((cx + R * n[0], cy + R * n[1]), n))
    def line(p0, p1, n, step=2.0):
        L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
        m = max(1, int(round(L / step)))
        for k in range(1, m):
            t = k / m
            out.append(((p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t), n))
    arc(W - Rb, -B + Rb, Rb, -90)
    line((W, -B + Rb), (W, T - Rt), (1, 0))
    arc(W - Rt, T - Rt, Rt, 0)
    line((W - Rt, T), (-(W - Rt), T), (0, 1))
    arc(-(W - Rt), T - Rt, Rt, 90)
    line((-W, T - Rt), (-W, -B + Rb), (-1, 0))
    arc(-(W - Rb), -B + Rb, Rb, 180)
    line((-(W - Rb), -B), (W - Rb, -B), (0, -1))
    return out

_OUT = None
def ring(d):
    """Outline offset inward by d (negative d = outward)."""
    global _OUT
    if _OUT is None:
        _OUT = outline()
    return [(p[0] - d * n[0], p[1] - d * n[1]) for p, n in _OUT]

def profile_front(o):
    a, b, zs = P['fa'], P['fb'], P['zs']
    pts = []
    for j in range(PROF_SEG + 1):
        t = (math.pi / 2) * j / PROF_SEG
        n = math.hypot(b * math.cos(t), a * math.sin(t))
        pts.append((a * (1 - math.cos(t)) - o * b * math.cos(t) / n, zs + b * math.sin(t) + o * a * math.sin(t) / n))
    return pts          # last point: d = a, z = face + o

def profile_back(o):
    a, b, zs, tb = P['ba'], P['bb'], P['zs'], P['bt']
    zf = P['back_z']
    def pt(t):
        n = math.hypot(b * math.cos(t), a * math.sin(t))
        return (a * (1 - math.cos(t)) - o * b * math.cos(t) / n, zs - b * math.sin(t) - o * a * math.sin(t) / n)
    pts = []
    if o >= 0:
        for j in range(PROF_SEG + 1):
            pts.append(pt(tb * j / PROF_SEG))
        if o > 0:   # round join at the crease
            n = math.hypot(b * math.cos(tb), a * math.sin(tb))
            ph0 = math.atan2(-a * math.sin(tb) / n, -b * math.cos(tb) / n)   # in (d,z) plane
            if ph0 < 0: ph0 += 2 * math.pi
            ph1 = 1.5 * math.pi
            c = (a * (1 - math.cos(tb)), zs - b * math.sin(tb))
            K = 6
            for k in range(1, K + 1):
                ph = ph0 + (ph1 - ph0) * k / K
                pts.append((c[0] + o * math.cos(ph), c[1] + o * math.sin(ph)))
    else:
        target = zf - o
        lo, hi = 0.0, tb
        for _ in range(60):
            mid = (lo + hi) / 2
            if pt(mid)[1] > target: lo = mid
            else: hi = mid
        tstar = (lo + hi) / 2
        for j in range(PROF_SEG + 1):
            pts.append(pt(tstar * j / PROF_SEG))
        pts[-1] = (pts[-1][0], target)
    return pts

def pillow(o=0.0, name='pillow'):
    """Closed solid of the body surface offset by o (true normal offset)."""
    pf = profile_front(o); pb = profile_back(o)
    rings = [(ring(d), z) for d, z in reversed(pb[1:])] + [(ring(d), z) for d, z in pf]
    return loft(rings, name)

def outline_poly(o):
    return ring(-o)

# -------------------------------------------------------------- build parts
def build():
    zs, face, back, ceil_, floor_ = P['zs'], P['face_z'], P['back_z'], P['ceil_z'], P['floor_z']
    W, T, B, wall = P['W'], P['T'], P['B'], P['wall']
    acx, acy = P['act_c']
    BIG = 80.0

    # ---------- outer body with ears
    outer = pillow(0.0, 'outer')
    ears = []
    for sx in (1, -1):
        a = math.radians(P['ear_ang'])
        rr = P['Rt'] - P['ear_in']
        c = (sx * ((W - P['Rt']) + rr * math.cos(a)), (T - P['Rt']) + rr * math.sin(a), zs)
        ears.append(ellipsoid(c, P['ear_r'], P['ear_r'], P['ear_rz'], 'ear'))
    union(outer, ears)

    def usb_cutter():
        hw, hh = P['usb_w'] / 2, P['usb_h'] / 2
        # stadium in (x, z) extruded along y
        M = Matrix(((1, 0, 0, P['usb_x']), (0, 0, 1, 0), (0, 1, 0, P['usb_z']), (0, 0, 0, 1)))
        return prism(rrect(0, 0, hw, hh, hh, 20), -(B + 8.0), -(P['pcb_hh'] - 0.4), 'usb', M)

    def btn_profile(grow):
        return rrect(P['btn_y'], zs, P['btn_hw'] + grow, P['btn_hh'] + grow, P['btn_hh'] + grow, 16)
    # map local (u=y, v=z, w=x) -> world
    MX = Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))

    def btn_socket():
        return prism(btn_profile(P['btn_clr']), W - 4.0, W + 4.0, 'btnsock', MX)

    # ---------- FRONT SHELL
    front = dup(outer, 'front')
    isect(front, box(-BIG, BIG, -BIG, BIG, zs, BIG))
    # strap lug (front shell only, sits on the parting plane)
    a = math.radians(P['lug_ang'])
    u = Vector((math.cos(a), math.sin(a), 0)); v = Vector((-math.sin(a), math.cos(a), 0))
    p0 = Vector((-(W - P['Rt']), T - P['Rt'], 0)) + P['Rt'] * u
    ML = Matrix(((u.x, v.x, 0, p0.x), (u.y, v.y, 0, p0.y), (0, 0, 1, 0), (0, 0, 0, 1)))
    L, hw, lt = P['lug_len'], P['lug_hw'], P['lug_t']
    cx = (L - 3.0) / 2; hx = (L + 3.0) / 2
    rb = 0.9
    lug_rings = [(rrect(cx, 0, hx, hw, 4.0, 12), zs)]
    lug_rings.append((rrect(cx, 0, hx, hw, 4.0, 12), zs + lt - rb))
    for k in range(1, 5):
        th = (math.pi / 2) * k / 4
        g = rb * (1 - math.cos(th))
        lug_rings.append((rrect(cx, 0, hx - g, hw - g, 4.0 - g, 12), zs + lt - rb + rb * math.sin(th)))
    lug = loft(lug_rings, 'lug', ML)
    slot = prism(rrect(4.4, 0, 1.5, 3.7, 1.5, 12), zs - 1, zs + lt + 1, 'slot', ML)
    cut(lug, slot)
    union(front, lug)
    cavity = pillow(-wall, 'cavity')
    cut(front, cavity, consume=False)
    # screw bosses
    inner_lim = pillow(-0.6, 'lim')
    bosses = [cyl(x, y, P['boss_od'] / 2, P['boss_tip'], ceil_ + 0.6) for x, y in P['holes']]
    b0 = bosses[0]; union(b0, bosses[1:])
    isect(b0, inner_lim, consume=False)
    union(front, b0)
    cutters = [cyl(x, y, P['pilot_d'] / 2, P['boss_tip'] - 1.0, P['pilot_top'], 32) for x, y in P['holes']]
    # visor recess + window through the ledge
    c = P['vis_clr']
    cutters.append(prism(rrect(acx, acy, P['vis_hw'] + c, P['vis_hh'] + c, P['vis_r'] + c, 20), P['vis_floor'], face + 3, 'visrec'))
    lg = P['ledge']
    cutters.append(prism(rrect(acx, acy, P['vis_hw'] - lg, P['vis_hh'] - lg, P['vis_r'] - lg, 20), ceil_ - 2, face + 3, 'visopen'))
    # relief above the OLED header solder joints
    cutters.append(box(-6.0, 6.0, 16.3, 19.3, ceil_ - 1.0, ceil_ + 0.7, 'hdr'))
    cutters.append(usb_cutter())
    cutters.append(btn_socket())
    cut(front, cutters)

    # ---------- BACK SHELL
    backs = dup(outer, 'back')
    isect(backs, box(-BIG, BIG, -BIG, BIG, -BIG, zs))
    cut(backs, cavity, consume=False)
    adds = []
    for x, y in P['holes']:
        adds.append(cyl(x, y, P['post_od_low'] / 2, floor_ - 0.6, P['post_step']))
        adds.append(cyl(x, y, P['post_od'] / 2, P['post_step'] - 0.2, P['post_top']))
    posts = adds[0]; union(posts, adds[1:])
    ins = P['insul']
    cut(posts, box(ins[0] - 0.3, ins[2] + 0.3, ins[1] - 0.3, ins[3] + 0.3, ins[4] - 0.35, ins[5] + 0.35, 'insul'))
    # alignment tongue (U shaped: sides + top), thick root inside the back wall
    tc, tt, th = P['tongue_clr'], P['tongue_t'], P['tongue_h']
    t_up = loft([(outline_poly(-(wall + tc)), zs - 0.2), (outline_poly(-(wall + tc)), zs + th - 0.4),
                 (outline_poly(-(wall + tc + 0.4)), zs + th)], 'tng')
    t_lo = prism(outline_poly(-1.0), zs - 3.5, zs, 'tnglo')
    union(t_up, t_lo)
    tin = wall + tc + tt
    cut(t_up, loft([(outline_poly(-(wall - 0.1)), zs - 5.0), (outline_poly(-(wall - 0.1)), zs - 3.5),
                    (outline_poly(-tin), zs - 3.5 + (tin - wall + 0.1)), (outline_poly(-tin), zs + th + 1)], 'tngin'))
    cut(t_up, [box(-BIG, BIG, -BIG, -9.0, -BIG, BIG),
               box(W - 5.0, W + 2, P['btn_y'] - 6.4, P['btn_y'] + 6.4, zs - 6.0, zs + 4.5)])
    # PCB edge locator tabs
    tabs = []
    ex = P['pcb_hw'] + P['tab_clr']; ey = P['pcb_hh'] + P['tab_clr']
    ztab = 1.0
    for sx in (1, -1):
        for yy in (-5.0, 13.5):
            x0, x1 = sorted((sx * ex, sx * (W + 2)))
            tabs.append(box(x0, x1, yy - 1.5, yy + 1.5, floor_ - 0.6, ztab))
    for xx in (-7.0, 7.0):
        tabs.append(box(xx - 1.5, xx + 1.5, ey, T + 2, floor_ - 0.6, ztab))
    tab = tabs[0]; union(tab, tabs[1:])
    # keep tabs inside the back wall below the parting plane and clear of the front shell above it
    lim = prism(outline_poly(-1.0), -BIG, zs, 'tablim')
    union(lim, prism(outline_poly(-(wall + 0.6)), zs - 0.2, ztab + 1))
    isect(tab, lim)
    tabs = [tab]
    union(posts, [t_up] + tabs)
    isect(posts, inner_lim)
    union(backs, posts)
    cutters = []
    for x, y in P['holes']:
        cutters.append(cyl(x, y, P['cbore_d'] / 2, back - 2.0, P['seat_z'], 40))
        cutters.append(cyl(x, y, P['clr_d'] / 2, P['seat_z'] - 0.5, 2.0, 32))
    cutters.append(usb_cutter())
    cutters.append(btn_socket())
    cut(backs, cutters)

    # ---------- POCKET (two glued-on halves)
    pk = pillow(P['pocket_gap'] + P['pocket_t'], 'pocket')
    isect(pk, box(-BIG, BIG, -BIG, P['lip_y'], -BIG, BIG))     # clip first so the inner cut crosses the lip plane
    cut(pk, pillow(P['pocket_gap'], 'pkin'))
    cut(pk, usb_cutter())
    pk_f = dup(pk, 'pocket_front'); pk_b = pk; pk_b.name = 'pocket_back'
    isect(pk_f, box(-BIG, BIG, -BIG, BIG, zs, BIG))
    isect(pk_b, box(-BIG, BIG, -BIG, BIG, -BIG, zs))
    pc = P['paw_clr']
    cut(pk_f, [prism(rrect(sx * P['paw_x'], P['paw_y'], P['paw_hw'] + pc, P['paw_hh'] + pc, P['paw_hh'] + pc, 16), 0, face + 5)
               for sx in (1, -1)])
    cut(pk_b, [cyl(x, y, 2.5, back - 5, back + 1, 40) for x, y in P['holes'][2:]])

    # ---------- PAWS
    paws = []
    for sx, nm in ((-1, 'paw_L'), (1, 'paw_R')):
        z0 = face + 0.05; z1 = face + P['paw_h']; rb = 1.3
        cxp = sx * P['paw_x']
        rings = [(rrect(cxp, P['paw_y'], P['paw_hw'], P['paw_hh'], P['paw_hh'], 16), z0),
                 (rrect(cxp, P['paw_y'], P['paw_hw'], P['paw_hh'], P['paw_hh'], 16), z1 - rb)]
        for k in range(1, 7):
            th_ = (math.pi / 2) * k / 6
            g = rb * (1 - math.cos(th_))
            rings.append((rrect(cxp, P['paw_y'], P['paw_hw'] - g, P['paw_hh'] - g, P['paw_hh'] - g, 16), z1 - rb + rb * math.sin(th_)))
        paw = loft(rings, nm)
        cut(paw, [box(cxp + dx - 0.3, cxp + dx + 0.3, P['paw_y'] - 3.2, P['paw_y'] - 0.6, z1 - 0.5, z1 + 1) for dx in (-1.15, 1.15)])
        paws.append(paw)

    # ---------- VISOR (black bezel with window over the active area)
    vz0 = P['vis_floor']; vz1 = vz0 + P['vis_t']; ch = 0.3
    vr = lambda g: rrect(acx, acy, P['vis_hw'] - g, P['vis_hh'] - g, P['vis_r'] - g, 20)
    visor = loft([(vr(0), vz0), (vr(0), vz1 - ch), (vr(ch), vz1)], 'visor')
    whw = (P['act'][2] - P['act'][0]) / 2 + P['win_margin']; whh = (P['act'][3] - P['act'][1]) / 2 + P['win_margin']
    wr = lambda g: rrect(acx, acy, whw + g, whh + g, P['win_r'] + g, 8)
    wch = 0.5
    cut(visor, loft([(wr(0), vz0 - 1), (wr(0), vz1 - wch), (wr(wch + 0.5), vz1 + 0.5)], 'win'))

    # ---------- BUTTON (decorative, captured between the shells)
    bp = lambda g: rrect(P['btn_y'], zs, P['btn_hw'] + g, P['btn_hh'] + g, P['btn_hh'] + g, 16)
    xin = W - wall - 0.65                # flange outer face
    xo = W + P['btn_out']; re = 1.0
    rings = [(bp(0.8), xin - 1.2), (bp(0.8), xin), (bp(0), xin), (bp(0), xo - re)]
    for k in range(1, 7):
        th_ = (math.pi / 2) * k / 6
        rings.append((bp(-re * (1 - math.cos(th_))), xo - re + re * math.sin(th_)))
    button = loft(rings, 'button', MX)

    # ---------- OLED SPACERS
    spacers = []
    for i, (x, y) in enumerate(P['holes']):
        s = cyl(x, y, P['spacer_od'] / 2, P['pcb_t'] + 0.04, P['pcb_t'] + 0.04 + P['spacer_h'], 48, 'spacer_%d' % (i + 1))
        cut(s, cyl(x, y, P['spacer_id'] / 2, 0, 5, 40))
        spacers.append(s)

    kill(outer, cavity)
    front.name = 'Hood_Front'; backs.name = 'Hood_Back'
    pk_f.name = 'Pocket_Front'; pk_b.name = 'Pocket_Back'
    visor.name = 'Visor'; button.name = 'Button'
    paws[0].name = 'Paw_L'; paws[1].name = 'Paw_R'
    parts = {'Hood_Front': front, 'Hood_Back': backs, 'Pocket_Front': pk_f, 'Pocket_Back': pk_b,
             'Visor': visor, 'Button': button, 'Paw_L': paws[0], 'Paw_R': paws[1]}
    for i, s in enumerate(spacers):
        s.name = 'Spacer_%d' % (i + 1); parts[s.name] = s
    return parts

# reference solids (not printed)
def build_hardware():
    hw = {}
    for i, (x, y) in enumerate(P['holes']):
        s = cyl(x, y, 1.0, P['seat_z'], P['seat_z'] + 10.0, 24, 'Screw_M2x10_%d' % (i + 1))
        union(s, cyl(x, y, 1.9, P['seat_z'] - 1.5, P['seat_z'], 24))
        hw[s.name] = s
    M = Matrix(((1, 0, 0, P['usb_x']), (0, 0, 1, 0), (0, 1, 0, P['usb_z']), (0, 0, 0, 1)))
    hw['USB_C_plug_envelope'] = prism(rrect(0, 0, 12.35 / 2, 6.5 / 2, 3.25, 16), -(P['B'] + 20.0), -(P['pcb_hh'] + 0.05), 'USB_C_plug_envelope', M)
    return hw

COLORS = {
    'Hood': (0.36, 0.24, 0.17, 1), 'Pocket': (0.76, 0.63, 0.47, 1), 'Paw': (0.86, 0.76, 0.62, 1),
    'Visor': (0.02, 0.02, 0.025, 1), 'Button': (0.93, 0.42, 0.10, 1), 'Spacer': (0.8, 0.8, 0.8, 1),
    'Screw': (0.6, 0.62, 0.65, 1), 'USB': (0.3, 0.5, 0.9, 1),
}
def material(key):
    m = bpy.data.materials.get('PK_' + key)
    if m is None:
        m = bpy.data.materials.new('PK_' + key)
        col = COLORS[key]
        m.diffuse_color = col
        try: m.use_nodes = True
        except Exception: pass
        if m.node_tree:
            b = m.node_tree.nodes.get('Principled BSDF')
            if b:
                b.inputs['Base Color'].default_value = col
                b.inputs['Roughness'].default_value = 0.12 if key == 'Visor' else 0.55
    return m

def finish(parts, coll_name):
    coll = bpy.data.collections.get(coll_name)
    if coll is None:
        coll = bpy.data.collections.new(coll_name)
        bpy.context.scene.collection.children.link(coll)
    for name, ob in parts.items():
        cleanup(ob, weld=1e-4, degen=1e-4)
        for c in list(ob.users_collection): c.objects.unlink(ob)
        coll.objects.link(ob)
        ob.name = name; ob.data.name = name
        key = name.split('_')[0]
        ob.data.materials.clear(); ob.data.materials.append(material(key))
        ob.color = COLORS[key]
        for poly in ob.data.polygons: poly.use_smooth = False
    return coll

def mesh_report(ob):
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bad = sum(1 for e in bm.edges if len(e.link_faces) != 2)
    vol = bm.calc_volume(signed=True)
    # connected components
    seen = set(); comps = 0
    for v in bm.verts:
        if v.index in seen: continue
        comps += 1; stack = [v]; seen.add(v.index)
        while stack:
            w = stack.pop()
            for e in w.link_edges:
                o = e.other_vert(w)
                if o.index not in seen: seen.add(o.index); stack.append(o)
    co = [v.co for v in bm.verts]
    mn = [min(c[i] for c in co) for i in range(3)]; mx = [max(c[i] for c in co) for i in range(3)]
    r = dict(verts=len(bm.verts), faces=len(bm.faces), nonmanifold_edges=bad, volume_mm3=round(vol, 2), pieces=comps,
             bbox=[round(a, 2) for a in mn + mx])
    bm.free()
    return r

def setup_scene():
    sc = bpy.context.scene
    sc.unit_settings.system = 'METRIC'
    sc.unit_settings.scale_length = 0.001
    sc.unit_settings.length_unit = 'MILLIMETERS'

def run():
    setup_scene()
    parts = build()
    finish(parts, 'Pocket_Case_PRINT')
    hw = build_hardware()
    finish(hw, 'Reference_Hardware')
    c = bpy.data.collections.get('_tmp')
    if c is not None and not c.objects:
        bpy.data.collections.remove(c)
    return parts, hw

# ------------------------------------------------------------ print export
RX180 = Matrix(((1, 0, 0, 0), (0, -1, 0, 0), (0, 0, -1, 0), (0, 0, 0, 1)))
LIPDN = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))      # print z = -y
XUP = Matrix(((0, 0, -1, 0), (0, 1, 0, 0), (1, 0, 0, 0), (0, 0, 0, 1)))        # print z = x
PRINT_ORIENT = {
    'Hood_Front': (Matrix.Identity(4), 'rim down, face up (supports inside only)'),
    'Hood_Back': (Matrix.Identity(4), 'flat back on the bed, no supports on visible faces'),
    'Pocket_Front': (LIPDN, 'lip edge on the bed, add a brim'),
    'Pocket_Back': (LIPDN, 'lip edge on the bed, add a brim'),
    'Visor': (RX180, 'front face down on a smooth plate for a glossy finish'),
    'Button': (XUP, 'flange on the bed'),
    'Paw_L': (Matrix.Identity(4), 'flat back on the bed'),
    'Paw_R': (Matrix.Identity(4), 'flat back on the bed'),
    'Spacer': (Matrix.Identity(4), 'flat'),
}

def print_tris(ob):
    """Triangles of ob in its recommended print orientation, resting on z=0, centred in XY."""
    key = ob.name if ob.name in PRINT_ORIENT else ob.name.split('_')[0]
    M = PRINT_ORIENT[key][0]
    bm = bmesh.new(); bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bmesh.ops.transform(bm, matrix=M, verts=bm.verts)
    xs = [v.co.x for v in bm.verts]; ys = [v.co.y for v in bm.verts]; zmin = min(v.co.z for v in bm.verts)
    off = Vector((-(min(xs) + max(xs)) / 2, -(min(ys) + max(ys)) / 2, -zmin))
    for v in bm.verts: v.co += off
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    tris = [(tuple(f.normal), [tuple(v.co) for v in f.verts]) for f in bm.faces]
    size = (max(xs) - min(xs), max(ys) - min(ys), max(v.co.z for v in bm.verts))
    bm.free()
    return tris, size

def write_stl(ob, path):
    import struct
    tris, size = print_tris(ob)
    with open(path, 'wb') as f:
        f.write(('Pocket keychain case - %s (mm)' % ob.name).encode().ljust(80, b' '))
        f.write(struct.pack('<I', len(tris)))
        for n, vs in tris:
            f.write(struct.pack('<12fH', n[0], n[1], n[2], *vs[0], *vs[1], *vs[2], 0))
    return len(tris), size
