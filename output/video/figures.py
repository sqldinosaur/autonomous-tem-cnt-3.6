"""Regenerate every figure used in the summary video, dark-themed for 1080p.

The report figures in output/artifact_report/ and output/visualisations/ are
page figures: white background, small type. On a dark slide they read as bright
rectangles pasted onto the deck. This rebuilds them from the same source data
(the archived temtwin frames and the benchmark trace) with the deck palette,
heavier type and a crop that actually shows the nanotube.
"""
import csv
from collections import defaultdict
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
from scipy.ndimage import uniform_filter

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / 'output' / 'artifact_report'
DEMO = Path.home() / 'repositories' / 'cab-ucf' / 'tem_cnt_data' / 'demo'
TRACE = ROOT / 'solution' / 'results' / 'benchmark' / 'trace.csv'
OUT = Path(__file__).resolve().parent / 'assets'
OUT.mkdir(parents=True, exist_ok=True)

BG = '#0B1622'
PANEL = '#13233A'
ACC = '#4FB3D9'
GOLD = '#E0A458'
GREEN = '#7FD1AE'
PINK = '#E0719B'
TEXT = '#EAF2F8'
MUTED = '#9BB0C3'
GRID = '#24405F'
DPI = 100


def crop_box(ref, size=210):
    """Window centred on the darkest (most tube-like) part of the frame."""
    smooth = uniform_filter(ref.astype(float), 9)
    cy, cx = np.unravel_index(np.argmin(smooth), smooth.shape)
    h, w = ref.shape
    half = size // 2
    cy = int(np.clip(cy, half, h - half))
    cx = int(np.clip(cx, half, w - half))
    return slice(cy - half, cy + half), slice(cx - half, cx + half)


def show(ax, frame, box=None, lo=1.5, hi=98.5):
    img = frame[box] if box else frame
    v0, v1 = np.percentile(img, [lo, hi])
    ax.imshow(img, cmap='gray', vmin=v0, vmax=v1, interpolation='bilinear')
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_color(GRID)
        s.set_linewidth(1.4)


def panel_label(ax, text, color=TEXT, size=15):
    ax.set_title(text, color=color, fontsize=size, pad=8, family='DejaVu Sans',
                 weight='bold')


def tag(ax, text, color=GOLD, size=13):
    ax.text(0.5, -0.07, text, color=color, fontsize=size, ha='center', va='top',
            transform=ax.transAxes, family='DejaVu Sans')


def figure(w, h):
    fig = plt.figure(figsize=(w, h), dpi=DPI)
    fig.patch.set_facecolor(BG)
    return fig


def save(fig, name):
    fig.savefig(OUT / f'{name}.png', dpi=DPI, facecolor=BG,
                bbox_inches='tight', pad_inches=0.12)
    plt.close(fig)
    print('figure', name)


# --------------------------------------------------------------- artefacts
def defocus():
    d = np.load(ART / 'defocus_frames.npz')
    keys = ['-20', '-65', '-100', '-140', '42']
    labels = ['−20 nm', '−65 nm', '−100 nm', '−140 nm', '+42 nm']
    meas = ['3.81 / 3.14', '3.76 / 3.35', '3.44 / 3.73', '3.49 / 3.68', '17.04']
    box = crop_box(d['-140'])
    fig = figure(15.0, 3.9)
    for i, (k, lab, m) in enumerate(zip(keys, labels, meas)):
        ax = fig.add_axes([0.012 + i * 0.198, 0.17, 0.178, 0.64])
        show(ax, d[k], box)
        col = GOLD if k == '42' else TEXT
        panel_label(ax, lab, color=col)
        tag(ax, f'{m} nm', color=GOLD if k == '42' else MUTED)
    fig.text(0.5, 0.955, 'Same tube, true outer diameter 5.69 nm — only the objective lens changes',
             color=MUTED, fontsize=16, ha='center', family='DejaVu Sans')
    save(fig, 'defocus')


def damage():
    d = np.load(ART / 'damage_frames.npz')
    box = crop_box(d['kv300_1'], size=240)
    rows = [
        ('300 kV  ·  above the knock-on threshold', 'kv300', [1, 4, 12, 24],
         ['2 s', '8 s', '24 s', '48 s'], GOLD),
        ('80 kV  ·  control', 'kv80', [1, 4, 12, 24],
         ['4 s', '16 s', '48 s', '96 s'], GREEN),
    ]
    fig = figure(13.0, 7.6)
    for r, (title, prefix, frames, labels, col) in enumerate(rows):
        y = 0.555 - r * 0.485
        fig.text(0.035, y + 0.385, title, color=col, fontsize=17, weight='bold',
                 family='DejaVu Sans')
        for i, (fr, lab) in enumerate(zip(frames, labels)):
            ax = fig.add_axes([0.035 + i * 0.238, y, 0.215, 0.345])
            show(ax, d[f'{prefix}_{fr}'], box)
            ax.text(0.5, -0.055, lab, color=MUTED, fontsize=14, ha='center',
                    va='top', transform=ax.transAxes, family='DejaVu Sans')
    save(fig, 'damage')


def film():
    names = ['single', 'few', 'multi']
    titles = ['single-walled', 'few-walled', 'multi-walled']
    noise = ['26.6 % noise', '38.7 % noise', '25.9 % noise']
    fig = figure(14.0, 5.2)
    for i, (n, t, s) in enumerate(zip(names, titles, noise)):
        ax = fig.add_axes([0.02 + i * 0.327, 0.13, 0.30, 0.72])
        img = mpimg.imread(str(DEMO / f'{n}.png'))
        if img.ndim == 3:
            img = img[..., 0]
        v0, v1 = np.percentile(img, [1.5, 98.5])
        ax.imshow(img, cmap='gray', vmin=v0, vmax=v1, interpolation='bilinear')
        ax.set_xticks([]); ax.set_yticks([])
        for sp in ax.spines.values():
            sp.set_color(GRID); sp.set_linewidth(1.4)
        # 20 nm scale bar: demo images are 512 px across 102 nm.
        px = img.shape[1] / 102.0
        ax.plot([18, 18 + 20 * px], [img.shape[0] - 22] * 2, color='white', lw=4,
                solid_capstyle='butt')
        ax.text(18, img.shape[0] - 32, '20 nm', color='white', fontsize=12,
                va='bottom', family='DejaVu Sans')
        panel_label(ax, t)
        tag(ax, s, color=MUTED)
    save(fig, 'film')


def tilt():
    d = np.load(ART / 'tilt_frames.npz')
    keys = ['0.0', '0.05', '0.1', '0.2']
    labels = ['0°', '2.9°', '5.7°', '11.5°']
    meas = ['3 widths', '6 fragments', 'no detection', 'no detection']
    cols = [GREEN, GOLD, PINK, PINK]
    box = crop_box(d['0.0'], size=240)
    fig = figure(13.6, 4.6)
    for i, (k, lab, m, c) in enumerate(zip(keys, labels, meas, cols)):
        ax = fig.add_axes([0.02 + i * 0.246, 0.16, 0.225, 0.66])
        show(ax, d[k], box)
        panel_label(ax, lab, color=c)
        tag(ax, m, color=c)
    fig.text(0.5, 0.96, 'Same tube, stage tilted out of the focal plane',
             color=MUTED, fontsize=16, ha='center', family='DejaVu Sans')
    save(fig, 'tilt')


# --------------------------------------------------------------- benchmark
def _curves():
    with TRACE.open() as fh:
        rows = [r for r in csv.DictReader(fh) if r['w1_nm']]
    data = defaultdict(lambda: defaultdict(list))
    for r in rows:
        data[r['policy']][r['sample']].append((float(r['instrument_s']), float(r['w1_nm'])))
    samples = sorted(set.intersection(*(set(g) for g in data.values())))
    end = max(v[-1][0] for g in data.values() for v in g.values())
    times = np.arange(0, end + 0.1, 0.1)
    out = {}
    for policy, group in data.items():
        curve = []
        for s in samples:
            t, v = np.array(sorted(group[s])).T
            curve.append(v[np.searchsorted(t, times, side='right') - 1])
        out[policy] = np.mean(curve, axis=0)
    return times, out


def convergence():
    times, curves = _curves()
    fig = figure(11.0, 6.4)
    ax = fig.add_axes([0.105, 0.14, 0.87, 0.78])
    ax.set_facecolor(PANEL)
    style = [('prior', 'Reactor prior', '#6B7E92', 2.4),
             ('fixed', 'Fixed imaging', '#C97B3C', 2.4),
             ('active', 'Active (defocus-aware)', ACC, 3.6)]
    for key, label, col, lw in style:
        ax.step(times, curves[key], where='post', color=col, lw=lw, label=label)
    final = curves['active'][-1]
    ax.axhline(final, color=ACC, ls=':', lw=1.6, alpha=0.6)
    ax.annotate(f'{final:.3f} nm', xy=(times[-1], final), xytext=(-12, 12),
                textcoords='offset points', color=ACC, fontsize=17, weight='bold',
                ha='right', family='DejaVu Sans')
    ax.annotate('active stops here\n20.9 s', xy=(20.9, final), xytext=(24, 1.60),
                textcoords='data', color=MUTED, fontsize=14, family='DejaVu Sans',
                arrowprops=dict(arrowstyle='->', color=MUTED, lw=1.4))
    ax.set_xlabel('Instrument time (s)', color=TEXT, fontsize=16, family='DejaVu Sans')
    ax.set_ylabel('Mean Wasserstein-1 (nm)', color=TEXT, fontsize=16, family='DejaVu Sans')
    ax.tick_params(colors=MUTED, labelsize=14)
    ax.grid(color=GRID, alpha=0.5, lw=0.9)
    ax.set_axisbelow(True)
    for s in ax.spines.values():
        s.set_color(GRID)
    ax.set_ylim(1.488, 1.722)
    leg = ax.legend(frameon=False, fontsize=15, loc='center left',
                    bbox_to_anchor=(0.06, 0.60))
    for t in leg.get_texts():
        t.set_color(TEXT)
    save(fig, 'convergence')


def per_specimen():
    with TRACE.open() as fh:
        rows = [r for r in csv.DictReader(fh) if r['w1_nm']]
    final = defaultdict(dict)
    for r in rows:
        final[r['policy']][r['sample']] = float(r['w1_nm'])
    names = sorted(final['active'], key=lambda s: int(s[1:]))
    gains = [(s, final['fixed'][s] - final['active'][s]) for s in names]
    top = sorted(gains, key=lambda kv: -kv[1])[:6]
    fig = figure(11.0, 6.4)
    ax = fig.add_axes([0.10, 0.15, 0.87, 0.76])
    ax.set_facecolor(PANEL)
    x = np.arange(len(top))
    fixed = [final['fixed'][s] for s, _ in top]
    active = [final['active'][s] for s, _ in top]
    ax.bar(x - 0.21, fixed, width=0.40, color='#C97B3C', label='Fixed imaging')
    ax.bar(x + 0.21, active, width=0.40, color=ACC, label='Active imaging')
    for i, (s, g) in enumerate(top):
        ax.text(i, max(fixed[i], active[i]) + 0.18, f'−{g:.2f}', color=GOLD,
                fontsize=15, ha='center', weight='bold', family='DejaVu Sans')
    ax.set_ylim(0, max(fixed) * 1.28)
    ax.set_xticks(x)
    ax.set_xticklabels([s for s, _ in top], fontsize=16, color=TEXT)
    ax.set_ylabel('Final Wasserstein-1 (nm)', color=TEXT, fontsize=16, family='DejaVu Sans')
    ax.tick_params(colors=MUTED, labelsize=14)
    ax.grid(axis='y', color=GRID, alpha=0.5, lw=0.9)
    ax.set_axisbelow(True)
    for s in ax.spines.values():
        s.set_color(GRID)
    leg = ax.legend(frameon=False, fontsize=15)
    for t in leg.get_texts():
        t.set_color(TEXT)
    fig.text(0.5, 0.955, 'Six specimens where active imaging gained the most',
             color=MUTED, fontsize=16, ha='center', family='DejaVu Sans')
    save(fig, 'per_specimen')


if __name__ == '__main__':
    defocus()
    damage()
    film()
    tilt()
    convergence()
    per_specimen()
