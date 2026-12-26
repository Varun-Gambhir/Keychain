"""DC copper sheet solve for the 3V3 distribution on Rev U and Rev W.
25 um square cells, ideal pad contacts, 35 um copper. Extracted from Validation/drop.py.
"""
import sexpdata as sp, math, sys, json
from pathlib import Path as P
from shapely.geometry import Point, LineString, box
from shapely.ops import unary_union
from shapely import contains_xy
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
ROOT = P('/Users/varungambhir/Documents/Keychain')
def ls(a, k): return [i for i in a if isinstance(i, list) and str(i[0]) == k]
def g(a, k): return next(iter(ls(a, k)), [None, ''])
def val(a, k): return g(a, k)[1]
results = {}
for v in sys.argv[1:] or ['U', 'W']:
    b = sp.loads((ROOT / ('Rev' + v) / 'Keychain.kicad_pcb').read_text())
    shapes = [[], []]; holes = []; targets = []
    for a in ls(b, 'segment'):
        if val(a, 'net') == '/3V3':
            shapes[int(val(a, 'layer') == 'F.Cu')].append(LineString([g(a, 'start')[1:], g(a, 'end')[1:]]).buffer(val(a, 'width') / 2))
    for a in ls(b, 'via'):
        if val(a, 'net') == '/3V3':
            x, y = g(a, 'at')[1:]; holes.append((x, y))
            for layer in shapes: layer.append(Point(x, y).buffer(.25))
    for a in ls(b, 'footprint'):
        r = g(a, 'property')[2]; x, y, *rot = g(a, 'at')[1:]; theta = math.radians(rot[0] if rot else 0)
        for p in ls(a, 'pad'):
            if val(p, 'net') != '/3V3': continue
            u, w, *z = g(p, 'at')[1:]; X = x + u * math.cos(theta) + w * math.sin(theta); Y = y + w * math.cos(theta) - u * math.sin(theta)
            W, H = g(p, 'size')[1:3]
            if z and z[0] % 180: W, H = H, W
            thru = str(p[2]) == 'thru_hole'
            for j in ([0, 1] if thru else [int(val(a, 'layer') == 'F.Cu')]):
                shapes[j].append(box(X - W / 2, Y - H / 2, X + W / 2, Y + H / 2))
            if thru: holes.append((X, Y))
            if r in ['JP1', 'U4', 'J1']: targets.append((r + '.' + p[1], X, Y))
    def idx(x, y): return (round((y - 69) * 40), round((x - 98) * 40))
    mask = np.array([contains_xy(unary_union(layer), np.arange(1500)[None, :] / 40 + 98, np.arange(1300)[:, None] / 40 + 69) for layer in shapes])
    a = np.full(mask.shape, -1); a[mask] = np.arange(mask.sum())
    i = []; j = []; G = []
    for axis in [1, 2]:
        q = np.roll(a, 1, axis=axis); m = (a != -1) & (q != -1)
        i.extend(a[m]); j.extend(q[m]); G.extend([1 / .000493] * m.sum())
    for x, y in holes:
        t, u = a[:, *idx(x, y)]; i.append(t); j.append(u); G.append(1 / .0015)
    assert min(i + j) >= 0
    n = len(G); G = np.array(G); A = coo_matrix((np.r_[G, G, -G, -G], (i + j + i + j, i + j + j + i)), shape=(mask.sum(),) * 2).tocsc()
    nodes = {r: a[0, *idx(x, y)] for r, x, y in targets}
    src = nodes['JP1.2']; A[src, src] += 1e5
    q = np.zeros(A.shape[0])
    for r, t in nodes.items():
        if r.startswith('U4'): q[t] = .30 / sum(k.startswith('U4') for k in nodes)
        if r.startswith('J1'): q[t] = .05
    result = spsolve(A, q)
    assert np.isfinite(result).all()
    res = {k: round(float(result[t]) * 1000, 3) for k, t in nodes.items()}
    results[v] = res
    print(v, int(mask.sum()), res, flush=True)
(ROOT / 'FinalReview' / 'si' / 'dc-drop.json').write_text(json.dumps(results, indent=2))
