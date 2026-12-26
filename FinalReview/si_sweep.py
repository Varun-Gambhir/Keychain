"""Isolated SI sweeps for the fixed-BOM designs Rev U (ESP32-H2FH4S) and Rev W (CH592F).
Adapted from Validation/sweep.py; outputs local CSVs and .cir files.
Run with the openEMS Python environment (sexpdata, numpy, scipy) and ngspice on PATH.
"""
import sexpdata as sp, math, csv, subprocess, itertools, re, sys
from pathlib import Path as P
ROOT = P('/Users/varungambhir/Documents/Keychain')
OUT = ROOT / 'FinalReview' / 'si'
OUT.mkdir(parents=True, exist_ok=True)

def ls(a, k): return [i for i in a if isinstance(i, list) and str(i[0]) == k]
def g(a, k): return next(iter(ls(a, k)), [None, ''])
def val(a, k): return g(a, k)[1]

def write(name, rows):
    with open(OUT / (name + '.csv'), 'w') as f:
        csv.writer(f).writerows(rows)

def nets_for(v):
    root = ROOT / ('Rev' + v)
    b = sp.loads((root / 'Keychain.kicad_pcb').read_text())
    nets = {}
    for a in ls(b, 'segment'):
        n = val(a, 'net')[1:]; m = nets.setdefault(n, [0, 0, 0])
        l = math.dist(g(a, 'start')[1:], g(a, 'end')[1:]); m[0] += l; m[2] += .000493 * l / val(a, 'width')
    for a in ls(b, 'via'):
        n = val(a, 'net')[1:]; m = nets.setdefault(n, [0, 0, 0]); m[1] += 1; m[2] += .0015
    write(v + '-copper', [['net', 'total_mm', 'via_count', 'sum_series_ohm_35um']] + [[k, *m] for k, m in sorted(nets.items())])
    return nets

def solve(v, name, cols, tests, keys, tran):
    rows = [cols + keys]
    for params, body, meas in tests:
        p = OUT / (v + '-' + name + '.cir')
        p.write_text('* ' + str(params) + '\n.options method=gear reltol=0.0005\n' + body + '\n.tran ' + tran + '\n' + meas + '\n.end\n')
        data = subprocess.run(['ngspice', '-b', str(p)], capture_output=True, text=True)
        if data.returncode or 'failed!' in data.stderr:
            raise RuntimeError(data.stderr[:500])
        vals = [float(re.search('^' + k + r'\s*=\s*([-+.\de]+)', data.stdout, re.M | re.I)[1]) for k in keys]
        rows.append(params + vals)
    write(v + '-' + name, rows)
    print(v, name, len(rows) - 1, flush=True)

def i2c(nets):
    for n, R, C, m in itertools.product(['SDA', 'SCL'], [10000, 5000, 3200], [15, 35, 65, 100, 150], [.75, 1.25]):
        length, holes, rr = nets[n]; c = m * (.11 * length + .35 * holes)
        yield [n, R, C, m], f"""Vcc vcc 0 3.3
Rup vcc a {R}
Vctrl ctrl 0 pulse(3.3 0 100n 2n 2n 5u 11u)
Ssink a 0 ctrl 0 sink
.model sink SW(Ron=40 Roff=1e12 Vt=1.65)
Ca a 0 {c/2+5}p
Rt a b {rr}
Lt b out {m*(.48*length+.8*holes)}n
Co out 0 {c/2+C}p""", """.meas tran tr trig v(out) val=.99 rise=1 targ v(out) val=2.31 rise=1
.meas tran tf trig v(out) val=2.31 fall=1 targ v(out) val=.99 fall=1
.meas tran low find v(out) at=90n"""

def uart(nets):
    for n, z, c, rt, rs in itertools.product(['TX', 'RX'], [50, 80, 110], [5, 25, 75], [.5, 2, 6], [15, 40, 80]):
        length, holes, rr = nets[n]; td = (6.1 * length + 9 * holes) / 4
        lines = '\n'.join(f"L{j} {a} t{j} {z*td}p\nR{j} t{j} {b} {rr/4}\nC{j} {b} 0 {td/z}p" for j, (a, b) in enumerate(zip(['a', 'b', 'c', 'd'], ['b', 'c', 'd', 'out'])))
        yield [n, z, c, rt, rs, 0], f"""Vs in 0 pulse(0 3.3 1n {rt}n {rt}n 400n 900n)
Rs in a {rs}
{lines}
Cout out 0 {c+.35*holes}p""", """.meas tran vmax MAX v(out)
.meas tran vmin MIN v(out)
.meas tran vhigh find v(out) at=300n
.meas tran vlow find v(out) at=780n
.meas tran delay trig v(in) val=1.65 rise=1 targ v(out) val=2.31 rise=1"""

def power(v, nets):
    for i, c, r, t in itertools.product([.05, .12, .25, .35], [.35, .7, 1], [.1, .3, .6], [20, 250]):
        length, holes, rr = nets['3V3']; cap = 11.31 if v == 'U' else 1.1
        yield [i, c, r, t], f"""Vreg vcc 0 3.3
Rsrc vcc a {r}
Ca a 0 {10*c}u
Rcu a b {rr+.04}
Lcu b out {length*.48+.8*holes}n
Rcap out d .04
Lcap d e 1n
Cload e 0 {cap*c}u
Iload out 0 pulse(.005 {i} 2u {t}n {t}n 20u 60u)""", """.meas tran vmin MIN v(out)
.meas tran vmax MAX v(out)
.meas tran plateau find v(out) at=21u"""

if __name__ == '__main__':
    for v in sys.argv[1:] or ['U', 'W']:
        nets = nets_for(v)
        solve(v, 'i2c', ['net', 'effective_pull_ohm', 'external_load_pF', 'parasitic_factor'], i2c(nets), ['tr', 'tf', 'low'], '5n 5.5u')
        solve(v, 'uart', ['net', 'line_Z', 'load_pF', 'edge_ns', 'driver_ohm', 'series_ohm'], uart(nets), ['vmax', 'vmin', 'vhigh', 'vlow', 'delay'], '0.1n 800n')
        solve(v, 'rail', ['load_A', 'cap_fraction', 'source_ohm', 'rise_ns'], power(v, nets), ['vmin', 'vmax', 'plateau'], '3n 40u')
