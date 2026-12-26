"""Board geometry maps and antenna detail for Rev U (ESP32-H2FH4S) and Rev W (CH592F).
Reads KiCad PCB files and manufacturing Gerbers; writes PNG visualizations.
"""
from pathlib import Path as P
import math, json
import sexpdata as sp
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPolygon, Circle as MplCircle, Rectangle
from matplotlib.collections import PolyCollection, LineCollection
from shapely.geometry import Polygon, LineString, Point, box

ROOT = P('/Users/varungambhir/Documents/Keychain')
OUT = ROOT / 'FinalReview' / 'plots'
OUT.mkdir(parents=True, exist_ok=True)

def ls(a, k): return [i for i in a if isinstance(i, list) and str(i[0]) == k]
def g(a, k): return next(iter(ls(a, k)), [None, ''])
def val(a, k): return g(a, k)[1]

def parse_pcb(v):
    b = sp.loads((ROOT / ('Rev' + v) / 'Keychain.kicad_pcb').read_text())
    shapes = []  # (kind, layer, net, geom, extra)
    # zones
    for z in ls(b, 'zone'):
        net = str(val(z, 'net'))
        for p in ls(z, 'filled_polygon'):
            lay = str(val(p, 'layer'))
            pts = [(q[1], q[2]) for q in ls(g(p, 'pts'), 'xy')]
            if len(pts) >= 3:
                shapes.append(('zone', lay, net, pts, None))
        for p in ls(z, 'polygon'):
            pts = [(q[1], q[2]) for q in ls(g(p, 'pts'), 'xy')]
            if len(pts) >= 3:
                # unfilled zone outline/keepout
                shapes.append(('zoneoutline', str(val(z, 'layer')), net, pts, None))
    # tracks
    for a in ls(b, 'segment'):
        lay = str(val(a, 'layer')); net = str(val(a, 'net')); w = float(val(a, 'width'))
        s = g(a, 'start')[1:3]; e = g(a, 'end')[1:3]
        shapes.append(('track', lay, net, [tuple(s), tuple(e)], w))
    # vias
    for a in ls(b, 'via'):
        at = g(a, 'at')[1:3]; size = float(val(a, 'size')); drill = float(val(a, 'drill')); net = str(val(a, 'net'))
        shapes.append(('via', '*', net, [tuple(at)], (size, drill)))
    # footprints/pads
    labels = []
    for fp in ls(b, 'footprint'):
        pr = {p[1]: p[2] for p in ls(fp, 'property') if len(p) >= 3}
        ref = pr.get('Reference', '?')
        x, y, *rot = g(fp, 'at')[1:]
        x = float(x); y = float(y); ang = math.radians(float(rot[0]) if rot else 0)
        labels.append((ref, pr.get('Value', ''), x, y, str(val(fp, 'layer'))))
        # footprint copper graphic rectangles (printed antenna on AE1)
        for gr in ls(fp, 'fp_rect'):
            if str(val(gr, 'layer')) == 'F.Cu':
                s = g(gr, 'start')[1:3]; e = g(gr, 'end')[1:3]
                xa, ya = float(s[0]) + x, float(s[1]) + y
                xb, yb = float(e[0]) + x, float(e[1]) + y
                shapes.append(('antrect', 'F.Cu', '/ANT', (min(xa, xb), min(ya, yb), max(xa, xb), max(ya, yb)), None))
        for p in ls(fp, 'pad'):
            if not p[1]: continue
            net = str(val(p, 'net')); lay = val(p, 'layers')
            if isinstance(lay, list): lays = [str(t) for t in lay]
            else: lays = [str(lay)]
            u, w, *pp = g(p, 'at')[1:]
            u = float(u); w = float(w); prot = math.radians(float(pp[0]) if pp else 0)
            px = x + u * math.cos(ang) + w * math.sin(ang)
            py = y + w * math.cos(ang) - u * math.sin(ang)
            W, H = map(float, g(p, 'size')[1:3])
            if prot % 180: W, H = H, W
            shape = str(p[3]); ptype = str(p[2])
            for L in lays:
                if L in ('F.Cu', 'B.Cu'):
                    shapes.append(('pad', L, net, (px, py, W, H), (shape, prot + ang)))
                elif L in ('*.Cu', 'F&B.Cu'):
                    shapes.append(('pad', 'F.Cu', net, (px, py, W, H), (shape, prot + ang)))
                    shapes.append(('pad', 'B.Cu', net, (px, py, W, H), (shape, prot + ang)))
    return shapes, labels

# net palette
COL = {
    'RF': '#ff8a00', 'ANT': '#ffb347', '3V3': '#ff4d6d', 'SDA': '#22d3ee', 'SCL': '#38bdf8',
    'TX': '#4ade80', 'RX': '#86efac', 'KEY': '#c084fc', 'BOOT': '#a78bfa', 'RST': '#a78bfa',
    'XT': '#fde047', 'XN': '#facc15', 'VINTA': '#fb7185', 'VDC': '#f43f5e', 'SYS': '#f59e0b',
    'GND': '#2f4a3a', 'VBUS': '#ef4444', 'BAT': '#fb923c', 'REG': '#f97316',
}
DEFAULT = '#9a6a3a'
GND = '#243b2f'
PADCOL = {'RF': '#ffb347', 'ANT': '#ffb347', '3V3': '#ff8fa3', 'SDA': '#67e8f9', 'SCL': '#7dd3fc'}
DEFAULT_PAD = '#e0b05a'
BG = '#0b1016'; BOARD = '#12251d'; OUTLINE = '#e5edf2'; TEXT = '#e8eef2'
KEY_REFS = {'J1': (0, -1.6), 'J2': (0, 1.8), 'U4': (0, 1.9), 'U2': (0, 1.9), 'U1': (0, 1.9), 'SW1': (0, -1.9),
            'Y1': (-1.5, -1.6), 'JP1': (-1.8, 0.5), 'J3': (0, -1.7), 'AE1': (0, -1.8), 'BT1': (0, 0)}

def draw_board(v, axis, layer, title, mirror=False):
    shapes, labels = parse_pcb(v)
    ax = axis
    ax.set_facecolor(BG)
    # board outline extent from tracks/board geometry: use edge cuts from shapes? parse separately known bbox
    # board local bbox from Gerber conversion is (99.3,70)-(136.1,111.0) absolute in PCB coords
    x0, x1, y0, y1 = 99.3, 136.1, 70.0, 111.0
    board = Rectangle((x0, y0), x1 - x0, y1 - y0, facecolor=BOARD, edgecolor=OUTLINE, lw=1.6, zorder=0)
    ax.add_patch(board)
    # zones
    for kind, lay, net, geom, extra in shapes:
        if kind != 'zone' or lay != layer: continue
        if mirror: pts = [(-px, py) for px, py in geom]
        else: pts = geom
        c = GND if net == '/GND' else COL.get(net[1:], '#3b2a1a')
        ax.add_patch(MplPolygon(pts, closed=True, facecolor=c, edgecolor='none', alpha=0.88, zorder=1))
    # tracks
    segs = []; cols = []; lws = []
    for kind, lay, net, geom, extra in shapes:
        if kind != 'track' or lay != layer: continue
        pts = [(-x, y) if mirror else (x, y) for x, y in geom]
        segs.append(pts); cols.append(COL.get(net[1:], DEFAULT)); lws.append(max(1.0, extra * 30))
    ax.add_collection(LineCollection(segs, colors=cols, linewidths=lws, capstyle='round', zorder=3))
    # printed antenna copper rectangles
    for kind, lay, net, geom, extra in shapes:
        if kind != 'antrect' or lay != layer: continue
        xa, ya, xb, yb = geom
        if mirror: xa, xb = -xb, -xa
        ax.add_patch(Rectangle((xa, ya), xb - xa, yb - ya, facecolor=COL['ANT'], edgecolor='none', zorder=3.5))
    # pads
    for kind, lay, net, geom, extra in shapes:
        if kind != 'pad' or lay != layer: continue
        px, py, W, H = geom; shape, ang = extra
        if mirror: px = -px
        c = PADCOL.get(net[1:], DEFAULT_PAD)
        if shape == 'circle':
            ax.add_patch(MplCircle((px, py), W / 2, facecolor=c, edgecolor='none', zorder=4))
        else:
            # rectangle rotated by ang; build corners
            ca, sa = math.cos(ang), math.sin(ang)
            if mirror: ca = -ca
            dx = np.array([-W/2, W/2, W/2, -W/2]); dy = np.array([-H/2, -H/2, H/2, H/2])
            X = px + dx * ca - dy * sa; Y = py + dx * sa + dy * ca
            ax.add_patch(MplPolygon(np.c_[X, Y], closed=True, facecolor=c, edgecolor='#3a2a12', lw=0.25, zorder=4))
    # vias on both layers
    for kind, lay, net, geom, extra in shapes:
        if kind != 'via': continue
        px, py = geom[0]; size, drill = extra
        if mirror: px = -px
        ax.add_patch(MplCircle((px, py), size / 2, facecolor='#d8b25c', edgecolor='#5b4318', lw=0.25, zorder=5))
        ax.add_patch(MplCircle((px, py), drill / 2, facecolor='#0b1016', edgecolor='none', zorder=6))
    # labels of key parts on this side (labels are footprint layer; show all labels on both for orientation?)
    for ref, value, x, y, flayer in labels:
        if ref not in KEY_REFS: continue
        side = 'B' if flayer == 'B.Cu' else 'F'
        # only label on matching view; J1 OLED has no footprint layer? show on front
        target_side = 'F' if layer == 'F.Cu' else 'B'
        if side != target_side and ref not in ('J1', 'AE1'): continue
        off = KEY_REFS.get(ref, (0, 0))
        dx, dy = off
        if mirror: dx = -dx
        tx, ty = (-x if mirror else x) + dx, y + dy
        ax.text(tx, ty, ref, color=TEXT, fontsize=6.5, ha='center', va='center', zorder=9,
                bbox=dict(boxstyle='round,pad=0.18', fc='#0b1016', ec='none', alpha=0.72))
    ax.set_xlim((x0 - 2.2, x1 + 2.2) if not mirror else (-x1 - 2.2, -x0 + 2.2))
    ax.set_ylim(y1 + 2.2, y0 - 2.2)
    ax.set_aspect('equal'); ax.axis('off')
    ax.set_title(title, color=TEXT, fontsize=11, loc='left', pad=6, weight='bold')

def board_maps():
    fig, axes = plt.subplots(2, 2, figsize=(13.2, 10.6), facecolor=BG)
    fig.subplots_adjust(left=.03, right=.97, top=.88, bottom=.05, wspace=.06, hspace=.14)
    fig.text(.03, .955, 'Keychain  /  board layout and critical nets', color=TEXT, weight='bold', fontsize=21)
    fig.text(.03, .922, 'Rev U  ESP32-H2FH4S  •  Rev W  CH592F  •  36.8 × 41.0 mm  •  2-layer, 1.2 mm  •  fixed parts, layout only', color='#9fb0bc', fontsize=10.5)
    draw_board('U', axes[0, 0], 'F.Cu', 'Rev U · Front copper (top view)')
    draw_board('U', axes[0, 1], 'B.Cu', 'Rev U · Back copper (viewed from bottom)', mirror=True)
    draw_board('W', axes[1, 0], 'F.Cu', 'Rev W · Front copper (top view)')
    draw_board('W', axes[1, 1], 'B.Cu', 'Rev W · Back copper (viewed from bottom)', mirror=True)
    # legend
    items = [('RF / ANT', COL['ANT']), ('3V3', COL['3V3']), ('I²C SDA/SCL', COL['SDA']), ('UART TX/RX', COL['TX']),
             ('KEY/RST', COL['KEY']), ('XTAL', COL['XT']), ('GND pour', '#3a6b52'), ('Other copper', DEFAULT), ('Pads', PADCOL['3V3'])]
    for i, (name, c) in enumerate(items):
        x = .035 + i * .095
        fig.patches.append(Rectangle((x, .012), .015, .013, transform=fig.transFigure, facecolor=c, edgecolor='none'))
        fig.text(x + .019, .014, name, color='#b8c6d0', fontsize=8)
    fig.savefig(OUT / 'board_maps.png', dpi=160, facecolor=BG)
    plt.close(fig)

def gerber_antenna(v):
    from gerbonara import GerberFile
    gpath = ROOT / ('Rev' + v) / ('Gerbers-Rev' + v) / 'Keychain-F_Cu.gtl'
    rects = []
    for o in GerberFile.open(gpath).objects:
        for primitive in o.to_primitives():
            (x, b), (u, y) = primitive.bounding_box()
            if type(primitive).__name__ == 'ArcPoly' and y <= -105.09 and x >= 116.69 and u <= 131.55 and b >= -110.01:
                rects.append(tuple(round(t, 4) for t in (x, -y, u, -b)))
    return gpath, rects

def antenna_zoom():
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(14.0, 6.9), facecolor=BG, gridspec_kw={'width_ratios': [1.22, 1]})
    fig.subplots_adjust(left=.025, right=.975, top=.84, bottom=.10, wspace=.06)
    fig.text(.03, .945, 'Printed inverted-F antenna  /  geometry and openEMS model', color=TEXT, weight='bold', fontsize=18)
    fig.text(.03, .908, 'Rev U and Rev W share the same 12-rectangle radiator; open end shortened 0.69 mm vs Rev T. Both copper layers are in the FDTD model.', color='#9fb0bc', fontsize=9.5)
    # full board antenna region: lower-right corner zoom
    for axis, v in [(ax, 'W')]:
        shapes, labels = parse_pcb(v)
        axis.set_facecolor(BG)
        x0, y0, x1, y1 = 108.0, 95.0, 136.1, 111.0
        axis.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, facecolor=BOARD, edgecolor=OUTLINE, lw=1.4))
        # draw both layers dim
        for layer, alpha, lw in [('F.Cu', .45, 3), ('B.Cu', .95, 5)]:
            segs = []; cols = []; lws = []
            for kind, lay, net, geom, extra in shapes:
                if lay != layer: continue
                if kind == 'zone':
                    pts = geom
                    c = '#1b3528' if net == '/GND' else '#3b2a1a'
                    axis.add_patch(MplPolygon(pts, closed=True, facecolor=c, edgecolor='none', alpha=.5 if layer == 'F.Cu' else .82, zorder=1))
                elif kind == 'track':
                    segs.append(geom); cols.append(COL.get(net[1:], DEFAULT)); lws.append(max(.8, extra * 24))
                elif kind == 'pad':
                    px, py, W, H = geom; shape, ang = extra
                    c = PADCOL.get(net[1:], DEFAULT_PAD)
                    if shape == 'circle': axis.add_patch(MplCircle((px, py), W / 2, facecolor=c, edgecolor='none', alpha=.85, zorder=4))
                    else:
                        ca, sa = math.cos(ang), math.sin(ang)
                        dx = np.array([-W/2, W/2, W/2, -W/2]); dy = np.array([-H/2, -H/2, H/2, H/2])
                        X = px + dx * ca - dy * sa; Y = py + dx * sa + dy * ca
                        axis.add_patch(MplPolygon(np.c_[X, Y], closed=True, facecolor=c, edgecolor='none', alpha=.85, zorder=4))
                elif kind == 'via':
                    px, py = geom[0]; size, drill = extra
                    axis.add_patch(MplCircle((px, py), size / 2, facecolor='#d8b25c', edgecolor='none', alpha=.9, zorder=5))
            axis.add_collection(LineCollection(segs, colors=cols, linewidths=lws, capstyle='round', alpha=alpha, zorder=3))
        gp, rects = gerber_antenna(v)
        for (xa, ya, xb, yb) in rects:
            axis.add_patch(Rectangle((xa, ya), xb - xa, yb - ya, facecolor='#ff8a00', edgecolor='#ffd08a', lw=.55, alpha=.95, zorder=7))
        # feed / short via near AE1 pad 2 and open end
        axis.plot([117.9], [105.35], marker='o', ms=7, mfc='none', mec='#22d3ee', mew=1.6, zorder=10)
        axis.annotate('printed IFA\n12 copper rectangles', xy=(123.0, 109.7), xytext=(109.2, 108.3), color=TEXT, fontsize=8.5,
                      arrowprops=dict(arrowstyle='->', color='#ffb347', lw=1.2),
                      bbox=dict(boxstyle='round,pad=.28', fc='#0b1016', ec='#ff8a00', alpha=.92))
        axis.annotate('ground keepout', xy=(126.0, 102.3), xytext=(125.0, 98.2), color=TEXT, fontsize=8.2, ha='center',
                      arrowprops=dict(arrowstyle='->', color='#ffb347', lw=1.0),
                      bbox=dict(boxstyle='round,pad=.22', fc='#0b1016', ec='none', alpha=.82))
        axis.annotate('feed / ground via\n(AE1 pad 2 at 117.9, 105.35)', xy=(117.9, 105.35), xytext=(111.0, 101.0), color='#67e8f9', fontsize=7.8,
                      arrowprops=dict(arrowstyle='->', color='#22d3ee', lw=1.0),
                      bbox=dict(boxstyle='round,pad=.22', fc='#0b1016', ec='#22d3ee', alpha=.85))
        axis.annotate('open end\n(trimmed 0.69 mm)', xy=(131.2, 106.7), xytext=(126.3, 100.2), color=TEXT, fontsize=8.0, ha='center',
                      arrowprops=dict(arrowstyle='->', color='#ffb347', lw=1.0),
                      bbox=dict(boxstyle='round,pad=.22', fc='#0b1016', ec='none', alpha=.82))
        axis.set_xlim(x0, x1); axis.set_ylim(y1, y0); axis.set_aspect('equal'); axis.axis('off')
        axis.set_title('Rev W · antenna region (front + back copper)', color=TEXT, fontsize=11, loc='left', weight='bold')
    # right: schematic illumination of the 12 radiator rectangles from Gerber
    bx.set_facecolor(BG)
    gp, rects = gerber_antenna('W')
    for i, (xa, ya, xb, yb) in enumerate(rects):
        bx.add_patch(Rectangle((xa, ya), xb - xa, yb - ya, facecolor='#ff8a00', edgecolor='#ffe0b0', lw=.7, alpha=.92))
        bx.text((xa + xb) / 2, (ya + yb) / 2, str(i + 1), color='#101010', fontsize=6.5, ha='center', va='center', weight='bold')
    bx.set_xlim(116.6, 132.2); bx.set_ylim(110.8, 104.5); bx.invert_yaxis(); bx.set_aspect('equal')
    bx.set_title('Radiator polygons extracted from Keychain-F_Cu.gtl (mm)', color=TEXT, fontsize=11, loc='left', weight='bold')
    bx.tick_params(colors='#9fb0bc', labelsize=8); bx.grid(alpha=.15, color='#9fb0bc')
    for s in bx.spines.values(): s.set_color('#33414a')
    bx.set_xlabel('x (mm)', color='#9fb0bc'); bx.set_ylabel('y (mm)', color='#9fb0bc')
    fig.savefig(OUT / 'antenna_zoom.png', dpi=160, facecolor=BG)
    plt.close(fig)
    return rects

if __name__ == '__main__':
    board_maps()
    rects = antenna_zoom()
    (ROOT / 'FinalReview' / 'reports' / 'antenna_rects_W.json').write_text(json.dumps(rects, indent=2))
    print('wrote board_maps.png, antenna_zoom.png; antenna rects', len(rects))
