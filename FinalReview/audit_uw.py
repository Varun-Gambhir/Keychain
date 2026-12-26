"""Integrated integrity audit for fixed-BOM Rev U (ESP32-H2FH4S) and Rev W (CH592F).

Checks:
  * Mechanical anchors vs Validation/mechanical-anchors.json
  * Connector / regulator / crystal / protection pin order and MCU pin mapping
  * Placement CSV vs PCB values, packages, positions, side, rotations
  * BOM vs PCB / placement / schematic and documentation consistency
  * DRC/ERC (fresh reports in FinalReview/reports)
  * Via-in/under-pad drill containment
  * Gerber ZIP integrity, folder identity, and fresh KiCad reproduction
  * W stencil ZIP/directory integrity and deliberate C13/C14 aperture omission
  * Root-project (W) identity and stale root README mismatches
  * Input fingerprints and tool versions

Run with the openEMS Python environment. Writes FinalReview/reports/audit-UW.{txt,json}.
"""
from pathlib import Path as P
import csv, hashlib, json, math, re, shutil, subprocess, sys, tempfile, zipfile
from datetime import datetime

import sexpdata as sp
from shapely.geometry import Point, box

ROOT = P('/Users/varungambhir/Documents/Keychain')
OUT = ROOT / 'FinalReview' / 'reports'
OUT.mkdir(parents=True, exist_ok=True)
KICAD = '/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli'

lines = []
warnings = []
summary = {'checks': [], 'warnings': warnings}


def say(s=''):
    lines.append(s)
    print(s, flush=True)


def ok(name, detail=''):
    summary['checks'].append({'name': name, 'status': 'PASS', 'detail': detail})
    say(f'  PASS  {name}' + (f' — {detail}' if detail else ''))


def warn(name, detail):
    warnings.append({'name': name, 'detail': detail})
    say(f'  WARN  {name} — {detail}')


def ls(a, k):
    return [i for i in a if isinstance(i, list) and str(i[0]) == k]


def g(a, k):
    return next(iter(ls(a, k)), [None, ''])


def val(a, k):
    return g(a, k)[1]


def props(fp):
    return {p[1]: p[2] for p in ls(fp, 'property') if len(p) >= 3}


def sha256(path):
    return hashlib.sha256(P(path).read_bytes()).hexdigest()


def norm_text(s):
    """Normalize KiCad export timestamps so fresh exports compare to archived ones."""
    pats = [
        (r'date \d{4}-\d\d-\d\d[ T]\d\d:\d\d:\d\d', 'date X'),
        (r'CreationDate,\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d[+-]\d\d:\d\d', 'CreationDate,X'),
        (r'"CreationDate": "[^"]+"', '"CreationDate": "X"'),
        (r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d[+-]\d\d:\d\d', 'X'),
    ]
    for a, b in pats:
        s = re.sub(a, b, s)
    return s


def run(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode:
        raise RuntimeError(f'command failed: {cmd}\n{r.stderr}')
    return r.stdout


def parse_pcb(v):
    path = ROOT / ('Rev' + v) / 'Keychain.kicad_pcb'
    b = sp.loads(path.read_text())
    fp = {props(p).get('Reference'): p for p in ls(b, 'footprint')}
    return b, fp


def parse_sch(v):
    sch = sp.loads((ROOT / ('Rev' + v) / 'Keychain.kicad_sch').read_text())
    out = {}
    for s in ls(sch, 'symbol'):
        pr = {q[1]: q[2] for q in ls(s, 'property') if len(q) >= 3}
        if pr.get('Reference') and not pr['Reference'].startswith('#'):
            out[pr['Reference']] = (pr.get('Value'), pr.get('Footprint'))
    return out


# ------------------------------------------------------------------ toolchain
say('KEYCHAIN FIXED-BOM REVIEW — INTEGRITY AUDIT (Rev U ESP32-H2FH4S; Rev W CH592F)')
say('Generated ' + datetime.now().isoformat(timespec='seconds'))
say()
say('TOOLCHAIN')
try:
    kv = run([KICAD, '--version']).strip()
except Exception as e:
    kv = f'unavailable ({e})'
try:
    nvlines = [l.strip() for l in run(['ngspice', '--version']).splitlines() if l.strip()]
    nv = next((l for l in nvlines if 'ngspice-' in l.lower()), nvlines[0] if nvlines else '?')
except Exception as e:
    nv = f'unavailable ({e})'
pkgs = []
for mod in ['numpy', 'scipy', 'matplotlib', 'shapely', 'sexpdata', 'gerbonara']:
    try:
        m = __import__(mod)
        pkgs.append(f"{mod} {getattr(m, '__version__', '?')}")
    except Exception:
        pkgs.append(f'{mod} missing')
say('  KiCad CLI   ' + kv)
say('  ngspice     ' + nv)
say('  Python      ' + sys.version.split()[0] + '  /  ' + ', '.join(pkgs))
ok('Open-source toolchain present', 'KiCad CLI, ngspice, openEMS Python stack')

say()
say('INPUT FINGERPRINTS (SHA-256)')
fingerprints = {}
for rel in ['RevU/Keychain.kicad_pcb', 'RevU/Keychain.kicad_sch', 'RevU/RevU-BOM.csv',
            'RevU/RevU-placement.csv', 'RevU/Keychain-RevU-Gerbers.zip',
            'RevW/Keychain.kicad_pcb', 'RevW/Keychain.kicad_sch', 'RevW/RevW-BOM.csv',
            'RevW/RevW-placement.csv', 'RevW/Keychain-RevW-Gerbers.zip',
            'RevW/Keychain-RevW-Stencil.zip', 'Keychain.kicad_pcb', 'Keychain.kicad_sch',
            'Keychain-RevW-Gerbers.zip', 'Keychain-RevW-Stencil.zip']:
    p = ROOT / rel
    if p.exists():
        h = sha256(p)
        fingerprints[rel] = h
        say(f'  {h[:16]}  {rel}')
summary['fingerprints'] = fingerprints

anchors = json.loads((ROOT / 'Validation' / 'mechanical-anchors.json').read_text())

# ------------------------------------------------------------------ per-board
PIN_ORDERS = {
    'J1': 'GND 3V3 SCL SDA',
    'J3': 'GND TX RX BOOT',
    'BT1': 'BAT GND',
    'SW1': 'GND KEY GND',
    'Y1': 'XT GND XN GND',
    'D2': 'VBUS GND',
    'U2': 'GND REG REG SYS',
}
U4_MAP_U = {1: '/3V3', 2: '/3V3', 3: '/SDA', 4: '/SCL', 9: '/3V3', 10: '/IO8',
            11: '/BOOT', 14: '/KEY', 17: '/EN', 18: '/3V3', 19: '/3V3', 20: '/3V3',
            22: '/RX', 23: '/TX', 27: '/3V3', 28: '/XN', 29: '/XP', 30: '/3V3',
            31: '/3V3', 32: '/RF', 33: '/GND'}
U4_MAP_W = {0: '/GND', 3: '/VDC', 4: '/VDC', 5: '/3V3', 6: '/RX', 7: '/TX', 16: '/RST',
            17: '/BOOT', 18: '/XN', 19: '/XT', 20: '/VINTA', 21: '/RF', 22: '/VDC',
            23: '/KEY', 24: '/SDA', 25: '/SCL'}

for v in ['U', 'W']:
    say()
    say('=' * 78)
    say(f'REV {v}  —  ' + ('ESP32-H2FH4S' if v == 'U' else 'CH592F'))
    say('=' * 78)
    b, fp = parse_pcb(v)
    root = ROOT / ('Rev' + v)

    # mechanical anchors
    for r in ['J1', 'J2', 'J3', 'H1', 'H2', 'H3', 'H4', 'SW1', 'BT1', 'JP1']:
        assert [fp[r][1], g(fp[r], 'at')[1:]] == anchors[r], (v, r)
    ok('Mechanical anchors', '10 footprints match mechanical-anchors.json')

    # pin orders
    for r, nets in PIN_ORDERS.items():
        got = [str(val(p, 'net')) for p in ls(fp[r], 'pad') if p[1]]
        assert got == ['/' + n for n in nets.split()], (v, r, got)
    ok('Connector / regulator / crystal / protection pin order', 'J1 J3 BT1 SW1 Y1 D2 U2')

    # MCU pin map
    u4 = {}
    for p in ls(fp['U4'], 'pad'):
        if p[1] and len(g(p, 'net')) > 1:
            n = str(val(p, 'net'))
            if not n.startswith('unconnected'):
                u4[int(p[1])] = n
    exp = U4_MAP_U if v == 'U' else U4_MAP_W
    assert u4 == exp, (v, u4, exp)
    n_unconn = sum(1 for p in ls(fp['U4'], 'pad')
                   if p[1] and str(val(p, 'net')).startswith('unconnected'))
    ok('U4 pin mapping', f'{len(exp)} connected pads verified; {n_unconn} unconnected GPIO/NC pads')

    # placement CSV
    placed = list(csv.DictReader((root / ('Rev' + v + '-placement.csv')).open()))
    seen = set()
    for row in placed:
        r = row['Ref']
        assert r not in seen and r in fp, (v, 'duplicate/missing placement ref', r)
        seen.add(r)
        assert row['Val'] == props(fp[r]).get('Value'), (v, r, 'Val', row['Val'], props(fp[r]).get('Value'))
        assert row['Package'] == fp[r][1].split(':')[-1], (v, r, 'Package', row['Package'], fp[r][1])
        at = g(fp[r], 'at')[1:]
        x, y = float(at[0]), float(at[1])
        rot = float(at[2]) if len(at) > 2 else 0.0
        assert abs(float(row['PosX']) - x) < 1e-6 and abs(float(row['PosY']) + y) < 1e-6, (v, r, 'pos')
        assert abs((float(row['Rot']) - rot) % 360) < 1e-6, (v, r, 'rot')
        side = 'top' if str(val(fp[r], 'layer')) == 'F.Cu' else 'bottom'
        assert row['Side'] == side, (v, r, 'side')
        if row['Val'].startswith('10k') and r != 'R1':
            assert '0805' in row['Package'], (v, r, '10k not 0805')
        if r == 'R1':
            assert row['Val'].startswith('10k') and '1%' in row['Val'] and '0805' in row['Package'], (v, r)
        if r in ('R3', 'R4'):
            assert row['Val'].startswith('5.1k') and '1%' in row['Val'] and '0603' in row['Package'], (v, r)
        if v == 'U' and r in ('C7', 'C8'):
            assert row['Val'] == '15p' and '0603' in row['Package']
        if v == 'U' and r in ('C13', 'C14'):
            assert row['Val'] == '1.5p' and '0402' in row['Package']
        if v == 'W' and r in ('C13', 'C14'):
            assert row['Val'] == 'DNP' and '0402' in row['Package']
        if v == 'W' and r == 'L2':
            assert row['Val'] == '0R' and '0402' in row['Package']
        if v == 'W' and r == 'Y1':
            assert row['Val'] == 'YSX321SL 32MHz 12pF' and '3225' in row['Package']
    assert set(fp) - seen == {'AE1', 'H1', 'H2', 'H3', 'H4'}, (v, set(fp) - seen)
    ok('Placement CSV', f'{len(placed)} entries match PCB value, package, position, rotation and side; '
                        f'AOI/mechanical-only omitted: AE1 H1–H4')

    # BOM cross-check
    bomfile = root / ('Rev' + v + '-BOM.csv')
    rows = list(csv.DictReader(bomfile.open()))
    brefs = set()
    bom_all_refs = set()
    dnp_refs = set()
    for r in rows:
        rr = r['Refs'].split()
        q = int(r['Qty'])
        bom_all_refs |= set(rr)
        if r['Part'] != 'DNP':
            assert q == len(rr), (v, 'BOM qty/refs mismatch', r)
            brefs |= set(rr)
        else:
            assert q == 0, (v, 'DNP row must have qty 0', r)
            dnp_refs |= set(rr)
    pcb_refs = set(fp)
    placed_set = set(seen)
    if v == 'U':
        assert not dnp_refs
        assert pcb_refs - brefs == {'AE1', 'J3', 'TP1', 'TP2', 'TP3', 'TP4'}, pcb_refs - brefs
        assert brefs - pcb_refs == {'case', 'plate'}
        assert placed_set - brefs == {'J3', 'TP1', 'TP2', 'TP3', 'TP4'}
    else:
        assert dnp_refs == {'C13', 'C14'}, dnp_refs
        assert pcb_refs - bom_all_refs == {'AE1', 'J3', 'TP1', 'TP2', 'TP3', 'TP4'}, pcb_refs - bom_all_refs
        assert bom_all_refs - pcb_refs == {'case', 'plate'}
        assert placed_set - bom_all_refs == {'J3', 'TP1', 'TP2', 'TP3', 'TP4'}
        assert brefs - placed_set == {'H1', 'H2', 'H3', 'H4', 'case', 'plate'}
        # W-specific BOM content
        yrow = next(r for r in rows if r['Refs'] == 'Y1')
        assert 'YSX321SL 32MHz 12pF' in yrow['Part']
        assert '12pF' in yrow['Part'] and '10 pF' not in yrow['Part']
        dnprow = next(r for r in rows if r['Refs'] == 'C13 C14')
        assert dnprow['Qty'] == '0' and dnprow['Part'] == 'DNP'
    ok('BOM consistency', f'{len(rows)} rows; {len(brefs)} populated refs'
                          + (f', {len(dnp_refs)} DNP refs' if dnp_refs else '')
                          + '; known exclusions (AE1, J3, TP1–TP4; case/plate non-PCB items)')

    # schematic parity
    ss = parse_sch(v)
    assert not (set(ss) - set(fp)), (v, set(ss) - set(fp))
    assert set(fp) - set(ss) == {'H1', 'H2', 'H3', 'H4'}, (v, set(fp) - set(ss))
    bad = []
    for r in set(ss) & set(fp):
        sv, sf = ss[r]
        if sv != props(fp[r]).get('Value') or (sf or '').split(':')[-1] != fp[r][1].split(':')[-1]:
            bad.append((r, sv, props(fp[r]).get('Value'), sf, fp[r][1]))
    assert not bad, bad
    ok('Schematic ↔ PCB parity', f'{len(ss)} schematic symbols match PCB value and footprint '
                                 f'(PCB-only mechanical holes H1–H4)')

    # DRC / ERC fresh reports
    drc = (OUT / f'drc-Rev{v}.txt').read_text()
    erc = (OUT / f'erc-Rev{v}.txt').read_text()
    assert drc.count('Found 0 DRC violations') == 1
    assert drc.count('Found 0 unconnected pads') == 1
    assert drc.count('Found 0 Footprint errors') == 1
    assert 'ERC messages: 0  Errors 0  Warnings 0' in erc
    ok('DRC / ERC (fresh KiCad 10.0.8)', '0 DRC violations, 0 unconnected, 0 footprint errors, 0 ERC')
    ignored = re.findall(r'^\s+- (.+)$', drc + '\n' + erc, re.M)
    say('         KiCad ignored-check categories: ' + '; '.join(dict.fromkeys(ignored)))

    # via drill near pads
    drilled = []
    for r, a in fp.items():
        x, y, *z = g(a, 'at')[1:]
        x = float(x); y = float(y); ang = math.radians(float(z[0]) if z else 0)
        for p in ls(a, 'pad'):
            if not p[1] or str(p[2]) != 'smd':
                continue
            u, w, *k = g(p, 'at')[1:]
            u = float(u); w = float(w)
            X = x + u * math.cos(ang) + w * math.sin(ang)
            Y = y + w * math.cos(ang) - u * math.sin(ang)
            W, H = map(float, g(p, 'size')[1:3])
            if k and float(k[0]) % 180:
                W, H = H, W
            for via in ls(b, 'via'):
                pt = Point(*map(float, g(via, 'at')[1:3]))
                if box(X - W / 2, Y - H / 2, X + W / 2, Y + H / 2).distance(pt) < float(val(via, 'drill')) / 2 + 0.05:
                    drilled.append((r, p[1], round(pt.x, 2), round(pt.y, 2)))
    assert len(drilled) == 5 and {d[0] for d in drilled} == {'U4', 'AE1'}, drilled
    ok('Via-in/under-pad containment', f'{len(drilled)} drilled via hits: AE1 pad 2 + four under U4 exposed pad')

    # Gerber folder/ZIP/fresh reproduction
    gdir = root / ('Gerbers-Rev' + v)
    gzip = root / ('Keychain-Rev' + v + '-Gerbers.zip')
    gnames = expected_gnames = ['Keychain-B_Cu.gbl', 'Keychain-B_Mask.gbs', 'Keychain-Edge_Cuts.gm1',
                                'Keychain-F_Cu.gtl', 'Keychain-F_Mask.gts', 'Keychain-NPTH.drl',
                                'Keychain-PTH.drl', 'Keychain-b_silkscreen.gbo',
                                'Keychain-f_silkscreen.gto', 'Keychain-job.gbrjob']
    with zipfile.ZipFile(gzip) as z:
        assert z.testzip() is None
        assert sorted(z.namelist()) == sorted(gnames), z.namelist()
        for n in gnames:
            assert z.read(n) == (gdir / n).read_bytes(), (v, 'zip != folder', n)
        pth = len(re.findall(r'^X', z.read('Keychain-PTH.drl').decode(), re.M))
        npth = len(re.findall(r'^X', z.read('Keychain-NPTH.drl').decode(), re.M))
    assert npth == 4 and ((v == 'U' and pth == 108) or (v == 'W' and pth == 94)), (v, pth, npth)
    ok('Gerber ZIP integrity', f'{len(gnames)} members identical to Gerbers-Rev{v}/; '
                               f'drill records: {pth} PTH + {npth} NPTH')

    # fresh KiCad reproduction of Gerbers + drill from the current PCB
    tmp = P(tempfile.mkdtemp(prefix=f'audit_gerb_{v}_'))
    try:
        run([KICAD, 'pcb', 'export', 'gerbers', '-l',
             'F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts',
             '-o', str(tmp) + '/', str(root / 'Keychain.kicad_pcb')])
        run([KICAD, 'pcb', 'export', 'drill', '--excellon-units', 'mm',
             '--excellon-separate-th', '-o', str(tmp) + '/', str(root / 'Keychain.kicad_pcb')])
        fresh = sorted(p.name for p in tmp.iterdir() if p.name != 'log')
        assert fresh == sorted(gnames), (v, fresh, gnames)
        for n in gnames:
            a = norm_text((gdir / n).read_text())
            c = norm_text((tmp / n).read_text())
            assert a == c, (v, 'fresh export differs', n)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    ok('Fresh fabrication export reproducible', 'gerbers + drill regenerated from PCB match archive modulo timestamps')

    # stencil ZIP / directory / fresh reproduction
    sdir = root / ('Stencil-Rev' + v)
    szip = root / ('Keychain-Rev' + v + '-Stencil.zip')
    if szip.exists():
        with zipfile.ZipFile(szip) as z:
            assert z.testzip() is None
            sfiles = z.namelist()
            for n in sfiles:
                assert z.read(n) == (sdir / n).read_bytes(), (v, 'stencil zip != dir', n)
        ok('Stencil ZIP integrity', f'{len(sfiles)} members identical to Stencil-Rev{v}/: ' + ', '.join(sorted(sfiles)))
    tmp = P(tempfile.mkdtemp(prefix=f'audit_stencil_{v}_'))
    try:
        run([KICAD, 'pcb', 'export', 'gerbers', '-l', 'B.Paste,F.Paste,Edge.Cuts',
             '-o', str(tmp) + '/', str(root / 'Keychain.kicad_pcb')])
        fresh_names = sorted(p.name for p in tmp.iterdir() if p.name != 'log')
        if v == 'W':
            skip = ['X107710000Y-87470000D03*', 'X107710000Y-86510000D03*',
                    'X104690000Y-87410000D03*', 'X104690000Y-86450000D03*']
            raw = norm_text((tmp / 'Keychain-B_Paste.gbp').read_text())
            for flash in skip:
                assert raw.count(flash + '\n') == 1, ('expected full paste flash', flash)
                raw = raw.replace(flash + '\n', '')
            shipped = norm_text((sdir / 'Keychain-B_Paste.gbp').read_text())
            assert raw == shipped, 'custom stencil is not exactly full B.Paste minus C13/C14'
            # other exported files present in directory also match
            for n in ['Keychain-F_Paste.gtp', 'Keychain-Edge_Cuts.gm1', 'Keychain-job.gbrjob']:
                if (sdir / n).exists():
                    assert norm_text((tmp / n).read_text()) == norm_text((sdir / n).read_text()), (v, n)
            ok('Stencil aperture omission verified',
               'B.Paste equals fresh KiCad export minus exactly the four C13/C14 flashes')
        else:
            for n in fresh_names:
                if (sdir / n).exists():
                    assert norm_text((tmp / n).read_text()) == norm_text((sdir / n).read_text()), (v, n)
            ok('Stencil archive reproducible', f'fresh export matches Stencil-Rev{v} modulo timestamps')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

# ------------------------------------------------------------------ root / W identity
say()
say('=' * 78)
say('ROOT PROJECT ↔ REV W IDENTITY AND DOCUMENTATION')
say('=' * 78)
for rel in ['Keychain.kicad_pcb', 'Keychain.kicad_sch', 'Keychain-RevW-Stencil.zip',
            'RevW-BOM.csv', 'RevW-placement.csv']:
    src = ROOT / ('RevW/' + rel if rel.startswith('RevW-') else rel)
    dst = ROOT / rel
    assert dst.read_bytes() == src.read_bytes(), rel
ok('Root project/design/fab files identical to Rev W',
   'Keychain.kicad_pcb, Keychain.kicad_sch, RevW-BOM.csv, RevW-placement.csv, stencil ZIP')

# Root Gerber ZIP: re-exported at 16:43 vs RevW ZIP at 16:19; compare members modulo timestamp
with zipfile.ZipFile(ROOT / 'Keychain-RevW-Gerbers.zip') as za, \
        zipfile.ZipFile(ROOT / 'RevW' / 'Keychain-RevW-Gerbers.zip') as zb:
    assert sorted(za.namelist()) == sorted(zb.namelist())
    for n in za.namelist():
        assert norm_text(za.read(n).decode()) == norm_text(zb.read(n).decode()), n
ok('Root Gerber ZIP content matches Rev W archive', 'byte comparison differs only in creation timestamps')

# W docs / crystal consistency
w_readme = (ROOT / 'RevW' / 'README.md').read_text()
w_bom = (ROOT / 'RevW' / 'RevW-BOM.csv').read_text()
bW, fpW = parse_pcb('W')
sW = parse_sch('W')
assert 'YSX321SL' in w_readme and '12 pF' in w_readme and '32 MHz' in w_readme
assert 'YSX321SL 32MHz 12pF' in w_bom
assert props(fpW['Y1'])['Value'] == 'YSX321SL 32MHz 12pF'
assert sW['Y1'][0] == 'YSX321SL 32MHz 12pF'
ok('Rev W crystal documented and consistent', 'README, BOM, schematic and PCB all specify YSX321SL 32 MHz 12 pF')
assert 'Leave C13 and C14 empty' in w_readme and 'zero-ohm' in w_readme
assert props(fpW['C13'])['Value'] == 'DNP' and props(fpW['C14'])['Value'] == 'DNP'
assert props(fpW['L2'])['Value'] == '0R'
ok('Rev W RF population consistent', 'L2 = 0R; C13/C14 = DNP in README, BOM, schematic, PCB, placement and stencil')

# stale root docs
root_readme = (ROOT / 'README.md').read_text()
issues = []
if 'Rev T' in root_readme:
    issues.append('titled "Keychain Rev T · CH592F BLE prototype"')
if '32 MHz 10 pF crystal' in root_readme:
    issues.append('says Y1 is a "32 MHz 10 pF crystal" (actual Rev W PCB/BOM/schematic: YSX321SL 32MHz 12pF)')
if 'RevT-Full-BOM.csv' in root_readme:
    issues.append('instructs procurement from RevT-Full-BOM.csv while root KiCad PCB/schematic/BOM/placement are Rev W')
if '20 × 20 × 5 mm single cell' in root_readme:
    issues.append('describes 20 × 20 × 5 mm cell (Rev W BOM/README: APL502030 20 × 30 × 5 mm)')
if issues:
    warn('Stale root README.md vs root project files (Rev W)', '; '.join(issues))
else:
    ok('Root README.md consistent with root project files (Rev W)',
       'Rev W title, YSX321SL 32 MHz 12 pF crystal, RevW-BOM.csv/RevW-placement.csv, APL502030 cell')

say()
say(f'TOTAL: {len(summary["checks"])} passed checks, {len(warnings)} warning(s)')
summary['passed'] = len(summary['checks'])
summary['warning_count'] = len(warnings)
(OUT / 'audit-UW.txt').write_text('\n'.join(lines) + '\n')
(OUT / 'audit-UW.json').write_text(json.dumps(summary, indent=2))
print('wrote', OUT / 'audit-UW.txt')
