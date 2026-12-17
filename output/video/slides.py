"""Render the 1920x1080 slides for the summary video.

Figures come from assets/ (built by figures.py) so the whole deck shares one
dark palette; nothing here reuses the white-background report figures.
"""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import matplotlib.image as mpimg

HERE = Path(__file__).resolve().parent
ASSETS = HERE / 'assets'
OUT = HERE / 'frames'
OUT.mkdir(parents=True, exist_ok=True)

BG = '#0B1622'
PANEL = '#13233A'
NAVY = '#12355B'
ACC = '#4FB3D9'
GOLD = '#E0A458'
GREEN = '#7FD1AE'
PINK = '#E0719B'
TEXT = '#EAF2F8'
MUTED = '#9BB0C3'
EDGE = '#24405F'

W, H = 1920, 1080
DPI = 100


def canvas():
    fig = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI)
    fig.patch.set_facecolor(BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis('off')
    ax.set_facecolor(BG)
    return fig, ax


def header(ax, kicker, title):
    ax.add_patch(FancyBboxPatch((0.0, 0.875), 1.0, 0.125, boxstyle='square,pad=0',
                                facecolor=NAVY, edgecolor='none'))
    ax.plot([0.0, 1.0], [0.873, 0.873], color=ACC, lw=2.5, solid_capstyle='butt')
    ax.text(0.045, 0.952, '   '.join(kicker.upper()), color=ACC, fontsize=13.5,
            weight='bold', va='center', family='DejaVu Sans')
    ax.text(0.045, 0.912, title, color=TEXT, fontsize=27, weight='bold',
            va='center', family='DejaVu Sans')


def footer(ax, note):
    ax.text(0.045, 0.035, note, color=MUTED, fontsize=12.5, va='center', family='DejaVu Sans')
    ax.text(0.955, 0.035, 'autonomous-tem-cnt-3.6', color='#44586E', fontsize=12.5,
            va='center', ha='right', family='DejaVu Sans')


def place_image(fig, path, rect, alpha=1.0):
    """Place an image inside rect=(x, y, w, h) preserving aspect ratio."""
    img = mpimg.imread(str(path))
    ih, iw = img.shape[0], img.shape[1]
    x, y, w, h = rect
    box_ar = (w * W) / (h * H)
    img_ar = iw / ih
    if img_ar > box_ar:
        nw, nh = w, w * (W / H) / img_ar
    else:
        nh, nw = h, h * (H / W) * img_ar
    axi = fig.add_axes([x + (w - nw) / 2, y + (h - nh) / 2, nw, nh])
    axi.imshow(img, alpha=alpha)
    axi.patch.set_alpha(0.0)
    axi.axis('off')
    return axi


def callout(ax, x, y, w, h, label, value, accent=GOLD, label_size=14.5, value_size=21):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.012,rounding_size=0.012',
                                facecolor=PANEL, edgecolor=EDGE, lw=1.5))
    ax.add_patch(FancyBboxPatch((x, y), 0.005, h, boxstyle='square,pad=0',
                                facecolor=accent, edgecolor='none'))
    ax.text(x + 0.026, y + h * 0.66, label, color=MUTED, fontsize=label_size,
            va='center', family='DejaVu Sans')
    ax.text(x + 0.026, y + h * 0.30, value, color=TEXT, fontsize=value_size,
            weight='bold', va='center', family='DejaVu Sans')


def save(fig, name):
    fig.savefig(OUT / f'{name}.png', dpi=DPI, facecolor=BG)
    plt.close(fig)
    print('slide', name)


# ----------------------------------------------------------------- slides
def s01_title():
    fig, ax = canvas()
    place_image(fig, ASSETS / 'film.png', (0.03, 0.05, 0.94, 0.42), alpha=0.50)
    ax.text(0.5, 0.80, 'Autonomous TEM', color=TEXT, fontsize=58, weight='bold',
            ha='center', va='center', family='DejaVu Sans')
    ax.text(0.5, 0.705, 'Carbon Nanotube Characterization', color=ACC, fontsize=36,
            weight='bold', ha='center', va='center', family='DejaVu Sans')
    ax.plot([0.36, 0.64], [0.645, 0.645], color=GOLD, lw=3)
    ax.text(0.5, 0.585, 'Artefacts  ·  Detectors  ·  Machine learning  ·  Results',
            color=MUTED, fontsize=21, ha='center', va='center', family='DejaVu Sans')
    ax.text(0.5, 0.025, '25 specimens  ·  12-frame budget  ·  temtwin simulator',
            color=MUTED, fontsize=17, ha='center', va='center', family='DejaVu Sans')
    save(fig, '01_title')


def s02_artefacts():
    fig, ax = canvas()
    header(ax, 'Section 1', 'Four artefacts stand between the image and the truth')
    cards = [
        ('Defocus /\nFresnel fringes', 'Extra fringes shift the\napparent wall pair', ACC),
        ('Beam damage\nknock-on', 'Dose changes the tube\nwhile you measure it', GOLD),
        ('Amorphous\nsupport film', 'Granular background\nhides thin tubes', GREEN),
        ('Projection\n& tilt', 'Focus gradient fragments\nthe same tube', PINK),
    ]
    for i, (title, sub, col) in enumerate(cards):
        x = 0.045 + i * 0.235
        ax.add_patch(FancyBboxPatch((x, 0.30), 0.21, 0.47,
                                    boxstyle='round,pad=0.012,rounding_size=0.014',
                                    facecolor=PANEL, edgecolor=EDGE, lw=1.5))
        ax.add_patch(FancyBboxPatch((x, 0.735), 0.21, 0.035, boxstyle='square,pad=0',
                                    facecolor=col, edgecolor='none'))
        ax.text(x + 0.015, 0.665, f'0{i+1}', color=col, fontsize=40, weight='bold',
                va='center', family='DejaVu Sans')
        ax.text(x + 0.015, 0.575, title, color=TEXT, fontsize=18.5, weight='bold',
                va='top', family='DejaVu Sans', linespacing=1.35)
        ax.text(x + 0.015, 0.435, sub, color=MUTED, fontsize=15.5, va='top',
                family='DejaVu Sans', linespacing=1.4)
    ax.text(0.5, 0.185, 'Every one of them moves the measured diameter — so we measured how much.',
            color=TEXT, fontsize=22, ha='center', va='center', family='DejaVu Sans')
    footer(ax, 'temtwin simulations on eval specimens S1 and S3')
    save(fig, '02_artefacts')


def s03_defocus():
    fig, ax = canvas()
    header(ax, 'Artefact 1', 'Defocus / Fresnel fringes')
    place_image(fig, ASSETS / 'defocus.png', (0.035, 0.42, 0.93, 0.41))
    callout(ax, 0.045, 0.10, 0.29, 0.22, 'True outer diameter', '5.69 nm', ACC)
    callout(ax, 0.355, 0.10, 0.29, 0.22, 'Underfocus −20 to −140 nm', '3.14 – 3.81 nm', GREEN)
    callout(ax, 0.665, 0.10, 0.29, 0.22, 'Overfocus +42 nm', '17.04 nm  ≈ 3× out', GOLD)
    footer(ax, 'eval-S1 · 200 kV · 100 kx · 4 s per frame · detector output, paired fringes')
    save(fig, '03_defocus')


def s04_damage():
    fig, ax = canvas()
    header(ax, 'Artefact 2', 'Beam damage and contamination')
    place_image(fig, ASSETS / 'damage.png', (0.035, 0.265, 0.93, 0.575))
    callout(ax, 0.075, 0.095, 0.38, 0.135, '300 kV · 48 s of dose',
            'diameter +2 %, noise +10 %', GOLD)
    callout(ax, 0.545, 0.095, 0.38, 0.135, '80 kV · 96 s of dose',
            'steady at 8.0 – 8.1 nm', GREEN)
    footer(ax, 'eval-S3 · 9.2 nm three-walled tube · cumulative exposure series')
    save(fig, '04_damage')


def s05_film():
    fig, ax = canvas()
    header(ax, 'Artefact 3', 'The amorphous support film')
    place_image(fig, ASSETS / 'film.png', (0.035, 0.30, 0.93, 0.54))
    callout(ax, 0.045, 0.095, 0.29, 0.145, 'Background noise', '25.9 – 38.7 %', GREEN)
    callout(ax, 0.355, 0.095, 0.29, 0.145, '0.9 nm single-wall tube', '0 detections', GOLD)
    callout(ax, 0.665, 0.095, 0.29, 0.145, '5.7 nm multi-wall tube', 'detected, CNR 2.6', ACC)
    footer(ax, 'demo dataset micrographs · 512 px across 102 nm')
    save(fig, '05_film')


def s06_tilt():
    fig, ax = canvas()
    header(ax, 'Artefact 4', 'Projection and stage tilt')
    place_image(fig, ASSETS / 'tilt.png', (0.035, 0.30, 0.93, 0.54))
    callout(ax, 0.045, 0.095, 0.29, 0.145, '0° tilt', '3 widths, 3.4 – 3.8 nm', GREEN)
    callout(ax, 0.355, 0.095, 0.29, 0.145, '2.9° tilt', '6 fragments, 2.0 – 4.8 nm', GOLD)
    callout(ax, 0.665, 0.095, 0.29, 0.145, '5.7° and 11.5°', 'tube gone — 0 detections', PINK)
    footer(ax, 'eval-S1 · same tube, stage tilted out of the focal plane')
    save(fig, '06_tilt')


def s07_detectors():
    fig, ax = canvas()
    header(ax, 'Section 2', 'Four detectors, the same photons')
    rows = [
        ('Reactor-log prior only', 1.7009, '#5B6F84'),
        ('Legacy fringe detector', 1.5000, ACC),
        ('Relative CTF inversion', 1.5032, GREEN),
        ('CTF + inverse-visibility', 1.4440, GOLD),
    ]
    x0, bw = 0.355, 0.42
    lo, hi = 1.40, 1.74
    for i, (label, val, col) in enumerate(rows):
        y = 0.70 - i * 0.135
        frac = (val - lo) / (hi - lo)
        ax.add_patch(FancyBboxPatch((x0, y - 0.042), bw, 0.084, boxstyle='square,pad=0',
                                    facecolor='#16293F', edgecolor='none'))
        ax.add_patch(FancyBboxPatch((x0, y - 0.042), max(0.01, bw * frac), 0.084,
                                    boxstyle='square,pad=0', facecolor=col, edgecolor='none'))
        ax.text(x0 - 0.022, y, label, color=TEXT, fontsize=19, ha='right', va='center',
                family='DejaVu Sans', weight='bold' if i == 3 else 'normal')
        ax.text(x0 + bw + 0.018, y, f'{val:.4f} nm', color=col if i == 3 else TEXT,
                fontsize=20, va='center', family='DejaVu Sans',
                weight='bold' if i == 3 else 'normal')
    ax.text(0.5, 0.145, 'Same acquisitions, same frames — only the width correction and weighting change.',
            color=MUTED, fontsize=19, ha='center', va='center', family='DejaVu Sans')
    ax.text(0.5, 0.085, 'Best variant: 1.4440 nm mean Wasserstein-1 error',
            color=GOLD, fontsize=23, ha='center', va='center', weight='bold', family='DejaVu Sans')
    footer(ax, 'offline physics benchmark · identical archived detections')
    save(fig, '07_detectors')


def s08_ml():
    fig, ax = canvas()
    header(ax, 'Section 3', 'The learning loop')
    boxes = [
        (0.045, 'Reactor log', 'catalyst · temperature\nfeed · time', ACC),
        (0.283, 'Kernel prior', '33 training specimens\nleave-one-out fit', ACC),
        (0.521, 'Active imaging', 'survey → target\nchoose mag & defocus', GOLD),
        (0.759, 'Weighted CDF', 'confidence filter\nfield mass cap', GREEN),
    ]
    for x, title, sub, col in boxes:
        ax.add_patch(FancyBboxPatch((x, 0.46), 0.196, 0.26,
                                    boxstyle='round,pad=0.012,rounding_size=0.014',
                                    facecolor=PANEL, edgecolor=col, lw=2))
        ax.text(x + 0.098, 0.665, title, color=col, fontsize=21, weight='bold',
                ha='center', va='center', family='DejaVu Sans')
        ax.text(x + 0.098, 0.565, sub, color=TEXT, fontsize=16, ha='center', va='center',
                family='DejaVu Sans')
    for x in (0.247, 0.485, 0.723):
        ax.add_patch(FancyArrowPatch((x, 0.59), (x + 0.03, 0.59), arrowstyle='-|>',
                                     mutation_scale=26, color=MUTED, lw=2.2))
    ax.add_patch(FancyArrowPatch((0.857, 0.455), (0.857, 0.355), arrowstyle='-',
                                 color=GOLD, lw=2.2))
    ax.add_patch(FancyArrowPatch((0.857, 0.355), (0.619, 0.355), arrowstyle='-',
                                 color=GOLD, lw=2.2))
    ax.add_patch(FancyArrowPatch((0.619, 0.355), (0.619, 0.455), arrowstyle='-|>',
                                 mutation_scale=26, color=GOLD, lw=2.2))
    ax.text(0.738, 0.325, 'the estimate picks the next shot', color=GOLD, fontsize=17,
            ha='center', va='center', family='DejaVu Sans', style='italic')
    callout(ax, 0.045, 0.085, 0.44, 0.19, 'Prior quality (leave-one-out)',
            '1.147 nm  →  0.855 nm', ACC)
    callout(ax, 0.515, 0.085, 0.44, 0.19, 'Stops when the CDF stabilises',
            'mean shift < 0.08 nm', GREEN)
    footer(ax, 'prior.py · agent.py · physics.py')
    save(fig, '08_ml')


def s09_results():
    fig, ax = canvas()
    header(ax, 'Section 4', 'The result on 25 specimens')
    place_image(fig, ASSETS / 'convergence.png', (0.035, 0.12, 0.60, 0.72))
    stats = [('Active policy', '1.499 nm', GOLD),
             ('Fixed imaging', '1.697 nm', '#6B7E92'),
             ('Reactor prior', '1.700 nm', '#6B7E92')]
    for i, (label, val, col) in enumerate(stats):
        y = 0.715 - i * 0.125
        ax.add_patch(FancyBboxPatch((0.655, y - 0.048), 0.30, 0.10,
                                    boxstyle='round,pad=0.01,rounding_size=0.012',
                                    facecolor=PANEL, edgecolor=EDGE, lw=1.5))
        ax.text(0.675, y + 0.012, label, color=MUTED, fontsize=16, va='center',
                family='DejaVu Sans')
        ax.text(0.675, y - 0.024, val, color=col, fontsize=24, weight='bold',
                va='center', family='DejaVu Sans')
    ax.text(0.805, 0.295, '11.7 % lower error', color=GOLD, fontsize=25, weight='bold',
            ha='center', va='center', family='DejaVu Sans')
    ax.text(0.805, 0.235, 'in 43 % less instrument time', color=TEXT, fontsize=19,
            ha='center', va='center', family='DejaVu Sans')
    ax.text(0.805, 0.175, '20.9 s  vs  36.8 s on the microscope', color=MUTED, fontsize=16,
            ha='center', va='center', family='DejaVu Sans')
    footer(ax, 'organiser benchmark · 12 frames per policy · lower Wasserstein-1 is better')
    save(fig, '09_results')


def s10_gains():
    fig, ax = canvas()
    header(ax, 'Section 4', 'Where the active agent wins hardest')
    place_image(fig, ASSETS / 'per_specimen.png', (0.055, 0.115, 0.58, 0.72))
    ax.text(0.80, 0.70, 'S15', color=GOLD, fontsize=46, weight='bold',
            ha='center', va='center', family='DejaVu Sans')
    ax.text(0.80, 0.625, '5.744 nm  →  3.748 nm', color=TEXT, fontsize=21,
            ha='center', va='center', family='DejaVu Sans')
    ax.text(0.80, 0.565, 'a single specimen improved by 1.99 nm', color=MUTED,
            fontsize=15.5, ha='center', va='center', family='DejaVu Sans')
    callout(ax, 0.665, 0.345, 0.28, 0.135, 'Improved · tied · worse', '10  ·  13  ·  2', ACC)
    callout(ax, 0.665, 0.165, 0.28, 0.135, 'Detections past the confidence floor', '37 of 76', GREEN)
    footer(ax, 'the 13 tied specimens keep their reactor-log prior — no update beats a wrong update')
    save(fig, '10_gains')


def s11_finale():
    fig, ax = canvas()
    ax.text(0.5, 0.80, 'Best or tied-best on', color=MUTED, fontsize=28,
            ha='center', va='center', family='DejaVu Sans')
    ax.text(0.5, 0.645, '23 of 25 specimens', color=TEXT, fontsize=76, weight='bold',
            ha='center', va='center', family='DejaVu Sans')
    ax.plot([0.33, 0.67], [0.545, 0.545], color=GOLD, lw=3)
    tiles = [('1.499 nm', 'mean W1 error', GOLD),
             ('20.9 s', 'instrument time', ACC),
             ('76', 'tube detections', GREEN)]
    for i, (val, label, col) in enumerate(tiles):
        x = 0.135 + i * 0.255
        ax.add_patch(FancyBboxPatch((x, 0.27), 0.225, 0.20,
                                    boxstyle='round,pad=0.012,rounding_size=0.014',
                                    facecolor=PANEL, edgecolor=EDGE, lw=1.5))
        ax.text(x + 0.1125, 0.405, val, color=col, fontsize=36, weight='bold',
                ha='center', va='center', family='DejaVu Sans')
        ax.text(x + 0.1125, 0.325, label, color=MUTED, fontsize=17,
                ha='center', va='center', family='DejaVu Sans')
    ax.text(0.5, 0.155, 'Smarter targeting beat more frames.', color=TEXT, fontsize=30,
            ha='center', va='center', weight='bold', family='DejaVu Sans')
    ax.text(0.5, 0.075, 'github.com/sqldinosaur/autonomous-tem-cnt-3.6', color='#44586E',
            fontsize=17, ha='center', va='center', family='DejaVu Sans')
    save(fig, '11_finale')


if __name__ == '__main__':
    for fn in (s01_title, s02_artefacts, s03_defocus, s04_damage, s05_film, s06_tilt,
               s07_detectors, s08_ml, s09_results, s10_gains, s11_finale):
        fn()
