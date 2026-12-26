"""EM result plots and tables from openEMS S-parameter exports.
Inputs: FullEM/<case>/s11.csv (1 GHz - 3.9 GHz, 1 MHz steps) and RevU/EM/<case>/s11.csv.
"""
from pathlib import Path as P
import csv
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = P('/Users/varungambhir/Documents/Keychain')
OUT = ROOT / 'FinalReview' / 'plots'
REP = ROOT / 'FinalReview' / 'reports'
BG = '#0b1016'; PANEL = '#101820'; TEXT = '#e8eef2'; MUTED = '#9fb0bc'; GRID = '#26333d'
plt.rcParams.update({'figure.facecolor': BG, 'axes.facecolor': PANEL, 'savefig.facecolor': BG,
    'text.color': TEXT, 'axes.labelcolor': TEXT, 'xtick.color': MUTED, 'ytick.color': MUTED,
    'axes.edgecolor': '#33414a', 'font.size': 9.5, 'axes.titleweight': 'bold', 'axes.titlesize': 11})

def load(case_path):
    return np.loadtxt(case_path, delimiter=',').T

def s11_from_z(f, r, x, ref):
    z = r + 1j * x
    return 20 * np.log10(np.abs((z - ref) / (z + ref)))

def style(ax):
    ax.grid(alpha=.18, color=GRID, lw=.6); ax.set_axisbelow(True)
    for s in ax.spines.values(): s.set_color('#33414a')

def full_cases():
    W = ['W1.0hood', 'W1.2hood', 'W1.6hood', 'W1.2hoodfine', 'W1.2hood-check']
    U = ['U1.0hood', 'U1.2hood', 'U1.6hood']
    rows = [['Board', 'mm', 'grid_mm', 'reference_ohm', 'dip_MHz', 'dip_dB', '2402_dB', '2440_dB', '2480_dB', 'worst_BLE_dB', 'worst_MHz', 'R_2440', 'X_2440']]
    data = {}
    for board, cases in [('W', W), ('U', U)]:
        for case in cases:
            p = ROOT / 'FullEM' / case / 's11.csv'
            f, d50, r, x = load(p)
            ref = 35 if board == 'U' else 50
            y = s11_from_z(f, r, x, ref)
            ble = (f >= 2402) & (f <= 2480); loc = (f >= 2200) & (f <= 2700)
            grid = .16 if 'fine' in case else .20
            row = [board, '(' + case[1:4] + ' mm' + (', rerun' if 'check' in case else '') + ')', grid, ref,
                   round(float(f[loc][y[loc].argmin()]), 1), round(float(y[loc].min()), 3),
                   *[round(float(np.interp([z], f, y)[0]), 3) for z in [2402, 2440, 2480]],
                   round(float(y[ble].max()), 3), round(float(f[ble][y[ble].argmax()]), 1),
                   round(float(np.interp(2440, f, r)), 2), round(float(np.interp(2440, f, x)), 2)]
            rows.append(row); data[case] = (f, y, r, x)
    with open(REP / 'em-fullboard-summary.csv', 'w', newline='') as fp:
        csv.writer(fp).writerows(rows)
    return data, rows

def em_fullboard():
    data, rows = full_cases()
    fig, axes = plt.subplots(2, 2, figsize=(14.2, 10.2), facecolor=BG)
    fig.subplots_adjust(left=.06, right=.975, top=.86, bottom=.07, wspace=.20, hspace=.36)
    fig.text(.03, .955, 'Full-board openEMS  /  input reflection at the RF pin', color=TEXT, weight='bold', fontsize=20)
    fig.text(.03, .918, '1–3.9 GHz sweep · 50 Ω port · FR-4 εr 4.3 · plastic hood εr 2.8 · APL502030 cell, USB and switch envelopes. Shaded band = 2.402–2.480 GHz.', color=MUTED, fontsize=9.5)
    ax = axes[0, 0]; style(ax)
    for case, col, lw, lab in [('W1.0hood', '#f59e0b', 1.7, 'W 1.0 mm'), ('W1.2hood', '#22d3ee', 2.3, 'W 1.2 mm'),
                               ('W1.2hoodfine', '#a78bfa', 1.6, 'W 1.2 mm · 0.16 mm mesh'), ('W1.6hood', '#f472b6', 1.7, 'W 1.6 mm')]:
        f, y, r, x = data[case]
        ax.plot(f, y, color=col, lw=lw, label=lab)
    ax.axvspan(2402, 2480, color='#22d3ee', alpha=.10); ax.axhline(-10, color='#fbbf24', ls='--', lw=1)
    ax.set(xlim=(2200, 2700), ylim=(-30, 1), xlabel='Frequency (MHz)', ylabel='Reflection (dB)')
    ax.set_title('Rev W · CH592F  /  50 Ω reference', loc='left', color=TEXT)
    ax.legend(fontsize=8, loc='lower right', framealpha=.9, facecolor=BG, edgecolor='#33414a', labelcolor=TEXT)
    ax.text(2402, -29.2, '−10 dB target', color='#fbbf24', fontsize=8)
    ax = axes[0, 1]; style(ax)
    for case, col, lw, lab in [('U1.0hood', '#f59e0b', 1.7, 'U 1.0 mm'), ('U1.2hood', '#22d3ee', 2.3, 'U 1.2 mm'), ('U1.6hood', '#f472b6', 1.7, 'U 1.6 mm')]:
        f, y, r, x = data[case]
        ax.plot(f, y, color=col, lw=lw, label=lab)
    ax.axvspan(2402, 2480, color='#f59e0b', alpha=.10); ax.axhline(-10, color='#fbbf24', ls='--', lw=1)
    ax.set(xlim=(2200, 2700), ylim=(-30, 1), xlabel='Frequency (MHz)', ylabel='Reflection (dB)')
    ax.set_title('Rev U · ESP32-H2FH4S  /  35 Ω chip-side target', loc='left', color=TEXT)
    ax.legend(fontsize=8, loc='lower right', framealpha=.9, facecolor=BG, edgecolor='#33414a', labelcolor=TEXT)
    ax.text(2402, -29.2, '−10 dB target', color='#fbbf24', fontsize=8)
    # impedance
    ax = axes[1, 0]; style(ax)
    f, y, r, x = data['W1.2hood']; m = (f >= 2300) & (f <= 2600)
    ax.plot(f[m], r[m], color='#22d3ee', lw=2.0, label='Rev W · R')
    ax.plot(f[m], x[m], color='#22d3ee', lw=1.5, ls='--', label='Rev W · X')
    f, y, r, x = data['U1.2hood']; m = (f >= 2300) & (f <= 2600)
    ax.plot(f[m], r[m], color='#f59e0b', lw=2.0, label='Rev U · R')
    ax.plot(f[m], x[m], color='#f59e0b', lw=1.5, ls='--', label='Rev U · X')
    ax.axhline(50, color='#22d3ee', ls=':', lw=1, alpha=.7); ax.axhline(35, color='#f59e0b', ls=':', lw=1, alpha=.7)
    ax.axhline(0, color=MUTED, lw=.8, alpha=.6); ax.axvspan(2402, 2480, color='#64748b', alpha=.12)
    ax.set(xlim=(2300, 2600), ylim=(-40, 130), xlabel='Frequency (MHz)', ylabel='Input impedance (Ω)')
    ax.set_title('Input impedance at 1.2 mm  ·  dotted = reference R', loc='left', color=TEXT)
    ax.legend(fontsize=8, loc='upper left', ncol=2, framealpha=.9, facecolor=BG, edgecolor='#33414a', labelcolor=TEXT)
    # reproducibility rerun
    ax = axes[1, 1]; style(ax)
    f1, y1, _, _ = data['W1.2hood']; f2, y2, _, _ = data['W1.2hood-check']; m = (f1 >= 2200) & (f1 <= 2700)
    ax.plot(f1[m], y1[m], color='#22d3ee', lw=2.2, label='W 1.2 mm · original run')
    ax.plot(f2[m], y2[m], color='#f472b6', lw=1.2, ls='--', label='W 1.2 mm · fresh rerun (48546 steps)')
    ax.axvspan(2402, 2480, color='#22d3ee', alpha=.10); ax.axhline(-10, color='#fbbf24', ls='--', lw=1)
    delta = np.abs(y1 - y2).max()
    ax.text(.04, .93, f'1–3.9 GHz max |ΔS11| = {delta:.3f} dB\nworst BLE: −11.123 dB (original)  /  −11.121 dB (rerun)', transform=ax.transAxes, va='top',
            color=TEXT, fontsize=8.5, bbox=dict(boxstyle='round,pad=.35', fc=BG, ec='#33414a'))
    ax.set(xlim=(2200, 2700), ylim=(-30, 1), xlabel='Frequency (MHz)', ylabel='Reflection (dB)')
    ax.set_title('Reproducibility  ·  same model rerun end-to-end', loc='left', color=TEXT)
    ax.legend(fontsize=8, loc='lower right', framealpha=.9, facecolor=BG, edgecolor='#33414a', labelcolor=TEXT)
    fig.savefig(OUT / 'em_fullboard.png', dpi=160, facecolor=BG)
    plt.close(fig)

def em_antenna():
    cases = [('Original in shell', 'board-hood-dense'), ('0.80 mm trim', 'board-hood-single-ultra'),
             ('Final dense', 'board-hood-tuned-single-dense'), ('Final ultra', 'board-hood-tuned-single-ultra'),
             ('Dk 4.0', 'board-hood-tuned-single-lowDk-fine'), ('Dk 4.6', 'board-hood-tuned-single-highDk-fine')]
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(14.2, 6.2), facecolor=BG, gridspec_kw={'width_ratios': [1.25, 1]})
    fig.subplots_adjust(left=.06, right=.975, top=.82, bottom=.13, wspace=.18)
    fig.text(.03, .94, 'Antenna-only openEMS screening  /  radiator + shell, 50 Ω port', color=TEXT, weight='bold', fontsize=18)
    fig.text(.03, .90, 'Twelve radiator rectangles in the same ground/board envelope. This is not a full-board probe or a gain/efficiency result.', color=MUTED, fontsize=9.5)
    style(ax)
    cols = ['#94a3b8', '#f59e0b', '#22d3ee', '#a78bfa', '#4ade80', '#f472b6']
    rows = [['Case', 'Resonance_MHz', 'Worst_BLE_dB', 'Peak_depth_dB']]
    for (name, case), col in zip(cases, cols):
        f, d, *_ = load(ROOT / 'RevU' / 'EM' / case / 's11.csv')
        ax.plot(f, d, color=col, lw=2.2 if 'tuned' in case else 1.5, label=f'{name}  ·  {f[d.argmin()]:.0f} MHz')
        ble = (f >= 2402) & (f <= 2480)
        rows.append([name, round(float(f[d.argmin()]), 1), round(float(d[ble].max()), 3), round(float(d.min()), 3)])
    ax.axvspan(2402, 2480, color='#22d3ee', alpha=.10); ax.axhline(-10, color='#fbbf24', ls='--', lw=1)
    ax.set(xlim=(2250, 2550), ylim=(-40, 1), xlabel='Frequency (MHz)', ylabel='Reflection (dB)')
    ax.set_title('Trim, mesh and dielectric comparison', loc='left', color=TEXT)
    ax.legend(fontsize=8, loc='lower right', framealpha=.92, facecolor=BG, edgecolor='#33414a', labelcolor=TEXT)
    with open(REP / 'em-antenna-summary.csv', 'w', newline='') as fp:
        csv.writer(fp).writerows(rows)
    # summary bars
    style(bx)
    names = [r[0] for r in rows[1:]]; worst = [r[2] for r in rows[1:]]
    ypos = np.arange(len(names))[::-1]
    bx.barh(ypos, worst, color=cols, height=.62)
    bx.axvline(-10, color='#fbbf24', ls='--', lw=1)
    for yp, w in zip(ypos, worst):
        bx.text(w + .3, yp, f'{w:.2f} dB', va='center', ha='left', color='#0b1016', fontsize=8.5, weight='bold')
    bx.set_yticks(ypos); bx.set_yticklabels(names, color=TEXT, fontsize=8.5)
    bx.set_xlim(-14, 0); bx.set_xlabel('Worst reflection in 2402–2480 MHz (dB)')
    bx.set_title('Worst in-band return loss', loc='left', color=TEXT)
    bx.grid(axis='x', alpha=.18, color=GRID); bx.set_axisbelow(True)
    fig.savefig(OUT / 'em_antenna_only.png', dpi=160, facecolor=BG)
    plt.close(fig)
    print('antenna summary', rows)

if __name__ == '__main__':
    em_fullboard()
    em_antenna()
    print('wrote em_fullboard.png, em_antenna_only.png, summaries')
