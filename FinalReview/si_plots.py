"""SI and DC-drop plots for Rev U (ESP32-H2FH4S) and Rev W (CH592F).

Reads FinalReview/si/{U,W}-{i2c,uart,rail,copper}.csv and dc-drop.json
(produced by si_sweep.py, dc_drop.py). Writes FinalReview/plots/si_margins.png
and FinalReview/reports/si-summary.json.
"""
from pathlib import Path as P
import csv, json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = P('/Users/varungambhir/Documents/Keychain')
OUT = ROOT / 'FinalReview' / 'plots'
REP = ROOT / 'FinalReview' / 'reports'
SI = ROOT / 'FinalReview' / 'si'
BG = '#0b1016'; PANEL = '#101820'; TEXT = '#e8eef2'; MUTED = '#9fb0bc'; GRID = '#26333d'
CYAN = '#22d3ee'; ORANGE = '#f59e0b'; VIOLET = '#a78bfa'; GREEN = '#4ade80'; PINK = '#f472b6'; RED = '#fb7185'
plt.rcParams.update({'figure.facecolor': BG, 'axes.facecolor': PANEL, 'savefig.facecolor': BG,
    'text.color': TEXT, 'axes.labelcolor': TEXT, 'xtick.color': MUTED, 'ytick.color': MUTED,
    'axes.edgecolor': '#33414a', 'font.size': 9.5, 'axes.titleweight': 'bold', 'axes.titlesize': 11})

def style(ax):
    ax.grid(alpha=.18, color=GRID, lw=.6); ax.set_axisbelow(True)
    for s in ax.spines.values():
        s.set_color('#33414a')

def rows(v, name):
    return list(csv.DictReader((SI / f'{v}-{name}.csv').open()))

def main():
    summary = {}
    fig, axes = plt.subplots(2, 2, figsize=(14.2, 9.8), facecolor=BG)
    fig.subplots_adjust(left=.065, right=.975, top=.845, bottom=.125, wspace=.20, hspace=.42)
    fig.text(.03, .955, 'Keychain  /  signal & supply integrity', color=TEXT, weight='bold', fontsize=20)
    fig.text(.03, .918, 'ngspice-47 transient sweeps (294 cases per board) + 35 µm copper sheet solve  ·  fixed purchased parts, layout-only comparison  ·  Rev U ESP32-H2FH4S vs Rev W CH592F',
             color=MUTED, fontsize=9.5)

    cols = {'U': ORANGE, 'W': CYAN}
    caps = [15, 35, 65, 100, 150]
    i2c_curve = {}
    for v in ['U', 'W']:
        d = rows(v, 'i2c')
        i2c_curve[v] = {}
        for R in [10000, 5000, 3200]:
            i2c_curve[v][R] = [max(float(x['tr']) for x in d
                                  if int(x['effective_pull_ohm']) == R and int(x['external_load_pF']) == c) * 1e9
                              for c in caps]
    summary['i2c_tr_ns_R10k'] = {v: dict(zip(map(str, caps), [round(x, 1) for x in i2c_curve[v][10000]])) for v in 'UW'}
    summary['i2c_tr_ns_R3k2_65pF'] = {v: round(i2c_curve[v][3200][caps.index(65)], 1) for v in 'UW'}

    ax = axes[0, 0]; style(ax)
    for R, ls, alpha in [(10000, '-', 1.0), (5000, '--', .75), (3200, ':', .75)]:
        for v in ['U', 'W']:
            col = cols[v] if R == 10000 else ('#f59e0b' if v == 'U' else '#22d3ee')
            lab = f'Rev {v} · {R/1000:.0f} kΩ' if R == 10000 else (f'{R/1000:.1f} kΩ' if v == 'W' and R != 10000 else None)
            ax.plot(caps, i2c_curve[v][R], ls, color=col, lw=2.0 if R == 10000 else 1.15,
                    alpha=alpha if R == 10000 else .45, marker='o' if v == 'W' else None, ms=3, label=lab)
    ax.axhline(1000, color=GREEN, ls='--', lw=1.1); ax.axhline(300, color=RED, ls='--', lw=1.1)
    ax.text(150, 1050, '100 kHz limit (1000 ns)', color=GREEN, fontsize=8, ha='right', va='bottom')
    ax.text(150, 320, '400 kHz limit (300 ns)', color=RED, fontsize=8, ha='right', va='bottom')
    ax.set(xlim=(10, 155), ylim=(0, 1450), xlabel='External load capacitance (pF)', ylabel='Worst-case 30–70% rise (ns)')
    ax.set_title('01  I²C rise time  ·  open-drain, 10 kΩ pull-ups (solid)', loc='left', color=TEXT)
    ax.legend(fontsize=7.5, loc='upper left', framealpha=.9, facecolor=BG, edgecolor='#33414a', labelcolor=TEXT)
    ax.text(.97, .55, 'Both boards at 65 pF, 10 kΩ:\nU 622 ns / W 623 ns → 400 kHz needs\nlower pull-ups or ≤35 pF load',
            transform=ax.transAxes, ha='right', va='top', color=TEXT, fontsize=8,
            bbox=dict(boxstyle='round,pad=.32', fc=BG, ec='#33414a'))

    uart = {}
    edge_x = [0.5, 2.0, 6.0]
    for v in ['U', 'W']:
        d = rows(v, 'uart')
        uart[v] = {
            'vmax': [max(float(x['vmax']) for x in d if float(x['edge_ns']) == e) for e in edge_x],
            'vmin': [min(float(x['vmin']) for x in d if float(x['edge_ns']) == e) for e in edge_x],
            'delay': [max(float(x['delay']) * 1e9 for x in d if float(x['edge_ns']) == e) for e in edge_x],
        }
    summary['uart_vmax_V'] = {v: dict(zip(map(str, edge_x), [round(x, 2) for x in uart[v]['vmax']])) for v in 'UW'}
    summary['uart_vmin_V'] = {v: dict(zip(map(str, edge_x), [round(x, 2) for x in uart[v]['vmin']])) for v in 'UW'}

    ax = axes[0, 1]; style(ax)
    for v in ['U', 'W']:
        col = cols[v]
        ax.plot(edge_x, uart[v]['vmax'], '-o', color=col, lw=2.0, ms=5, label=f'Rev {v} · peak (overshoot)')
        ax.plot(edge_x, uart[v]['vmin'], '--s', color=col, lw=1.5, ms=4, alpha=.8, label=f'Rev {v} · trough (undershoot)')
    ax.axhline(3.6, color=RED, ls='--', lw=1.1)
    ax.axhline(0.0, color=MUTED, lw=.8, ls=':')
    ax.axhline(3.3, color=MUTED, lw=.8, ls=':')
    ax.text(6.0, 3.68, '3.6 V overshoot screen', color=RED, fontsize=8, ha='right')
    ax.text(6.0, 3.34, '3.3 V logic', color=MUTED, fontsize=8, ha='right')
    ax.set(xlim=(0.3, 6.2), ylim=(-1.7, 5.0), xlabel='Driver edge time (ns)', ylabel='Extreme voltage across sweep (V)')
    ax.set_xticks(edge_x)
    ax.set_title('02  UART line response  ·  all Z₀ / load / driver / series corners', loc='left', color=TEXT)
    ax.legend(fontsize=7.3, loc='center right', framealpha=.9, facecolor=BG, edgecolor='#33414a', labelcolor=TEXT, ncol=1)
    ax.text(.03, .05, 'Unclamped model (IC ESD/clamp diodes excluded).\nFast 0.5 ns edges reach W 4.62 V / U 4.39 V; bench-check with real drivers.',
            transform=ax.transAxes, color=TEXT, fontsize=7.8, va='bottom',
            bbox=dict(boxstyle='round,pad=.3', fc=BG, ec='#33414a'))

    rail_loads = [50, 120, 250, 350]
    rail = {}
    for v in ['U', 'W']:
        d = rows(v, 'rail')
        rail[v] = [min(float(x['vmin']) for x in d if round(float(x['load_A']) * 1000) == l) for l in rail_loads]
    summary['rail_vmin_V'] = {v: dict(zip(map(str, rail_loads), [round(x, 3) for x in rail[v]])) for v in 'UW'}

    ax = axes[1, 0]; style(ax)
    for v in ['U', 'W']:
        ax.plot(rail_loads, rail[v], '-o', color=cols[v], lw=2.2, ms=5, label=f'Rev {v}')
        for x, y in zip(rail_loads, rail[v]):
            ax.annotate(f'{y:.2f}', (x, y), textcoords='offset points',
                        xytext=(0, 7) if v == 'W' else (0, -8),
                        ha='center', va='bottom' if v == 'W' else 'top',
                        color=cols[v], fontsize=7.5)
    ax.axhline(3.0, color=RED, ls='--', lw=1.1)
    ax.text(50, 3.008, '3.0 V low-rail screen', color=RED, fontsize=8, va='bottom')
    ax.set(xlim=(20, 380), ylim=(2.85, 3.34), xlabel='Assumed load step on 3V3 rail (mA)', ylabel='Lowest simulated voltage (V)')
    ax.set_xticks(rail_loads)
    ax.set_title('03  Supply stress sweep  ·  regulator + 3V3 copper + decoupling', loc='left', color=TEXT)
    ax.legend(fontsize=8, loc='upper right', framealpha=.9, facecolor=BG, edgecolor='#33414a', labelcolor=TEXT)
    ax.text(.03, .05, 'Worst over source impedance, cap fraction and rise time.\nU dips below 3.0 V near 350 mA; W stays ≥3.05 V.',
            transform=ax.transAxes, color=TEXT, fontsize=7.8, va='bottom',
            bbox=dict(boxstyle='round,pad=.3', fc=BG, ec='#33414a'))

    dc = json.loads((SI / 'dc-drop.json').read_text())
    dc_max = {}
    for v in ['U', 'W']:
        u4 = {k: x for k, x in dc[v].items() if k.startswith('U4')}
        dc_max[v] = {'U4': max(u4.values()), 'J1': dc[v]['J1.2'],
                     'U4_total_series_ohm': None}
    # 3V3 copper series resistance from W/U-copper.csv
    for v in ['U', 'W']:
        r = next(x for x in csv.DictReader((SI / f'{v}-copper.csv').open()) if x['net'] == '3V3')
        dc_max[v]['3V3_series_ohm'] = round(float(r['sum_series_ohm_35um']), 4)
        dc_max[v]['3V3_mm'] = round(float(r['total_mm']), 1)
    summary['dc_drop_mV'] = dc_max

    ax = axes[1, 1]; style(ax)
    x = np.arange(2); w = .34
    u4v = [dc_max['U']['U4'], dc_max['W']['U4']]
    j1v = [dc_max['U']['J1'], dc_max['W']['J1']]
    b1 = ax.bar(x - w / 2, u4v, width=w, color=[ORANGE, CYAN], edgecolor='none', label='at MCU 3V3 pin (300 mA total)')
    b2 = ax.bar(x + w / 2, j1v, width=w, color=[ORANGE, CYAN], edgecolor='none', alpha=.45, hatch='//', label='at OLED connector J1 (50 mA)')
    for rect, val in list(zip(b1, u4v)) + list(zip(b2, j1v)):
        ax.text(rect.get_x() + rect.get_width() / 2, rect.get_height() + .8, f'{val:.1f} mV',
                ha='center', va='bottom', color=TEXT, fontsize=8.5, weight='bold')
    ax.set_xticks(x); ax.set_xticklabels(['Rev U · ESP32-H2FH4S', 'Rev W · CH592F'], color=TEXT)
    ax.set_ylim(0, 45); ax.set_ylabel('DC IR drop (mV)')
    ax.set_title('04  DC copper drop  ·  3V3 sheet solve, 35 µm Cu', loc='left', color=TEXT)
    ax.legend(fontsize=7.5, loc='upper right', framealpha=.9, facecolor=BG, edgecolor='#33414a', labelcolor=TEXT)
    ax.text(.03, .80, f"3V3 path R:  U {dc_max['U']['3V3_series_ohm']*1000:.0f} mΩ / {dc_max['U']['3V3_mm']:.0f} mm, {len([k for k in dc['U'] if k.startswith('U4')])} taps\n"
                      f"                    W {dc_max['W']['3V3_series_ohm']*1000:.0f} mΩ / {dc_max['W']['3V3_mm']:.0f} mm, 1 MCU 3V3 pin\n"
                      f"Rev W cuts MCU-pin drop {dc_max['U']['U4']:.1f} → {dc_max['W']['U4']:.1f} mV ({dc_max['U']['U4']/dc_max['W']['U4']:.1f}× lower)",
            transform=ax.transAxes, va='top', color=TEXT, fontsize=7.8,
            bbox=dict(boxstyle='round,pad=.32', fc=BG, ec='#33414a'))

    fig.text(.03, .055, 'Screens: I²C 30–70% rise ≤300 ns at 400 kHz / ≤1000 ns at 100 kHz; UART 3.6 V overshoot; rail 3.0 V. '
             'UART extremes exclude IC clamps; all margins require bench verification on the assembled board.',
             color=MUTED, fontsize=8.5)
    fig.savefig(OUT / 'si_margins.png', dpi=160, facecolor=BG)
    plt.close(fig)

    (REP / 'si-summary.json').write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))
    print('wrote', OUT / 'si_margins.png')

if __name__ == '__main__':
    main()
