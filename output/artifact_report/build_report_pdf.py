"""Build the TEM artifacts PDF report from temtwin run results and demo images."""
import json, os
from pathlib import Path
import numpy as np
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

OUT = Path('/Users/dineshkrishnakumar/Documents/Default Project/autonomous-tem-cnt-3.6-main/output/artifact_report')
DEMO = Path('/Users/dineshkrishnakumar/repositories/cab-ucf/tem_cnt_data/demo')
PDF = Path('/Users/dineshkrishnakumar/Documents/Default Project/autonomous-tem-cnt-3.6-main/output/TEM_Twin_Artifacts_Report.pdf')
BENCH = Path('/Users/dineshkrishnakumar/Documents/Default Project/autonomous-tem-cnt-3.6-main/output/results_data/benchmark_summary.json')

# Unicode-capable fonts (DejaVu Sans ships with matplotlib).
import matplotlib
_FD = Path(matplotlib.__file__).parent / 'mpl-data' / 'fonts' / 'ttf'
pdfmetrics.registerFont(TTFont('DV', str(_FD / 'DejaVuSans.ttf')))
pdfmetrics.registerFont(TTFont('DV-Bold', str(_FD / 'DejaVuSans-Bold.ttf')))
pdfmetrics.registerFont(TTFont('DV-Obl', str(_FD / 'DejaVuSans-Oblique.ttf')))
pdfmetrics.registerFont(TTFont('DV-BoldObl', str(_FD / 'DejaVuSans-BoldOblique.ttf')))
pdfmetrics.registerFontFamily('DV', normal='DV', bold='DV-Bold', italic='DV-Obl', boldItalic='DV-BoldObl')

ss = getSampleStyleSheet()
NAVY = colors.HexColor('#12355B')
ACC = colors.HexColor('#2E86AB')
GREY = colors.HexColor('#555555')
LIGHT = colors.HexColor('#EEF3F8')

title = ParagraphStyle('title', parent=ss['Title'], fontName='DV-Bold', fontSize=21, leading=26, textColor=NAVY, spaceAfter=4)
subtitle = ParagraphStyle('subtitle', parent=ss['Normal'], fontName='DV', fontSize=10.5, leading=14.5, textColor=GREY, alignment=TA_CENTER, spaceAfter=10)
h1 = ParagraphStyle('h1', parent=ss['Heading1'], fontName='DV-Bold', fontSize=13.5, leading=17, textColor=NAVY, spaceBefore=9, spaceAfter=4)
h2 = ParagraphStyle('h2', parent=ss['Heading2'], fontName='DV-Bold', fontSize=10.5, leading=13.5, textColor=ACC, spaceBefore=5, spaceAfter=3)
body = ParagraphStyle('body', parent=ss['BodyText'], fontName='DV', fontSize=8.8, leading=12.0, alignment=TA_JUSTIFY, spaceAfter=3.5)
bullet = ParagraphStyle('bullet', parent=body, leftIndent=10, bulletIndent=2, spaceAfter=2)
small = ParagraphStyle('small', parent=body, fontSize=7.6, leading=9.8, textColor=GREY, alignment=TA_LEFT)
cap = ParagraphStyle('cap', parent=ss['Normal'], fontName='DV-Obl', fontSize=7.6, leading=9.8, textColor=GREY, alignment=TA_CENTER, spaceAfter=6)
cell = ParagraphStyle('cell', parent=ss['Normal'], fontName='DV', fontSize=7.8, leading=9.8, textColor=colors.black)
cellh = ParagraphStyle('cellh', parent=cell, fontName='DV-Bold', textColor=colors.white)


def P(text, style=body):
    return Paragraph(text, style)


def B(text):
    return Paragraph(text, bullet, bulletText='\u2022')


def img(path, width_mm, max_h_mm=115):
    w, h = PILImage.open(path).size
    width = width_mm * mm
    height = width * h / w
    maxh = max_h_mm * mm
    if height > maxh:
        height = maxh
        width = height * w / h
    return Image(str(path), width=width, height=height)


def fig(story, path, caption, width_mm=170, max_h_mm=115):
    im = img(path, width_mm, max_h_mm)
    im.hAlign = 'CENTER'
    story.append(KeepTogether([im, P(caption, cap)]))


def table(data, col_widths=None, header=True, font_size=8.3, zebra=True):
    wrapped = []
    for r, row in enumerate(data):
        if header and r == 0:
            wrapped.append([Paragraph(str(c), ParagraphStyle('ch', parent=cellh, fontSize=font_size, leading=font_size + 2)) for c in row])
        else:
            wrapped.append([Paragraph(str(c), ParagraphStyle('cc', parent=cell, fontSize=font_size, leading=font_size + 2)) if not isinstance(c, Paragraph) else c for c in row])
    t = Table(wrapped, colWidths=col_widths, repeatRows=1 if header else 0)
    style = [
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('TOPPADDING', (0, 0), (-1, -1), 2.5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2.5),
        ('LEFTPADDING', (0, 0), (-1, -1), 4),
        ('RIGHTPADDING', (0, 0), (-1, -1), 4),
    ]
    if header:
        style += [('BACKGROUND', (0, 0), (-1, 0), NAVY)]
    if zebra:
        for r in range(1 if header else 0, len(wrapped)):
            if (r % 2) == (0 if header else 1):
                style.append(('BACKGROUND', (0, r), (-1, r), LIGHT))
    style.append(('GRID', (0, 0), (-1, -1), 0.25, colors.HexColor('#B8C4D0')))
    t.setStyle(TableStyle(style))
    return t


def footer(canv, doc):
    canv.saveState()
    canv.setFont('DV', 7.2)
    canv.setFillColor(GREY)
    canv.drawString(18 * mm, 10 * mm, 'TEM artifacts and CNT diameter measurement — temtwin study')
    canv.drawRightString(210 * mm - 18 * mm, 10 * mm, f'Page {doc.page}')
    canv.setStrokeColor(colors.HexColor('#CCCCCC'))
    canv.line(18 * mm, 13 * mm, 210 * mm - 18 * mm, 13 * mm)
    canv.restoreState()


def load(name, default=None):
    p = OUT / name
    if p.exists():
        return json.loads(p.read_text())
    return default


def fmt(x, nd=2):
    try:
        return f'{float(x):.{nd}f}'
    except Exception:
        return str(x)


def main():
    ft = load('focus_tilt_results.json', {})
    dm = load('damage_results.json', {})
    am = load('amorphous_stats.json', [])
    bench = load(str(BENCH), {}) or {}
    try:
        bench = json.loads(BENCH.read_text())
    except Exception:
        bench = {}
    story = []

    # ---------------- Cover / summary ----------------
    story.append(Spacer(1, 12 * mm))
    story.append(P('TEM Imaging Artifacts and CNT Diameter Measurement', title))
    story.append(P('A temtwin simulation study on the Machine Learning for Microscopy Hackathon 3 demo and eval datasets', subtitle))
    story.append(Spacer(1, 3 * mm))

    story.append(P('Executive summary', h1))
    story.append(P('This report documents how four TEM image-formation and specimen artifacts affect carbon-nanotube (CNT) '
                   'diameter measurement. The artifacts were observed by running the hackathon\'s <b>temtwin</b> simulator '
                   '(<i>cab-ucf/tem_sim</i>) on specimens from the <b>eval</b> dataset (25 TOML specimens, S1–S25) and are '
                   'illustrated alongside the <b>demo</b> reference micrographs (<i>single.png</i>, <i>few.png</i>, '
                   '<i>multi.png</i>). Quantitative benchmark context is taken from the existing 25-specimen evaluation '
                   'outputs in <i>solution/results/benchmark/</i>.'))
    story.append(B('<b>Defocus / Fresnel fringes:</b> apparent wall spacing varies with objective defocus because the '
                   'phase-contrast transfer function (CTF) moves the fringe peaks; measuring inner vs outer fringes over- or '
                   'under-estimates the true diameter.'))
    story.append(B('<b>Beam damage (knock-on):</b> repeated exposure — especially above the carbon knock-on threshold — '
                   'degrades, breaks, or shrinks walls; contamination builds an amorphous carbon layer on the tube and biases '
                   'diameter upward with dose.'))
    story.append(B('<b>Amorphous support film:</b> granular phase-contrast background buries weak-scattering thin tubes '
                   '(SWCNTs ≲2 nm); the demo images show 26–39% relative background noise and the 0.9 nm eval-S1 tube was not '
                   'detected at 4 s while thicker tubes were.'))
    story.append(B('<b>Projection &amp; tilt:</b> bundles overlap and stage tilt introduces a focus gradient along the tube, '
                   'shifting edge contrast and apparent width.'))
    story.append(Spacer(1, 2 * mm))

    # ---------------- Artifact summary table ----------------
    story.append(P('1. Artifacts at a glance', h1))
    rows = [
        ['Artifact / Source', 'Visual effect in TEM', 'Impact on diameter measurement'],
        ['Defocus / Fresnel fringes', 'Extra bright/dark parallel lines appear inside or outside the true carbon walls.',
         'Over- or underestimation depending on whether inner or outer interference fringes are measured.'],
        ['Beam damage (knock-on)', 'Wall breaking, amorphous carbon buildup, or tube shrinkage/collapse under high kV.',
         'Progressive distortion of the true diameter during prolonged exposure.'],
        ['Amorphous support film', 'Granular phase-contrast background ("salt-and-pepper" noise) overlapping the tube.',
         'Obscures wall edges, especially for weak-scattering SWCNTs (< 2 nm).'],
        ['Projection & tilt', 'Bundled or overlapping tubes, or tubes tilted out of the focal plane.',
         'Focus gradient across the field of view shifts edge contrast along the same tube.'],
    ]
    story.append(table(rows, col_widths=[33 * mm, 62 * mm, 79 * mm]))
    story.append(Spacer(1, 2 * mm))

    # ---------------- Data and methods ----------------
    story.append(P('2. Data, simulator and methods', h1))
    story.append(P('<b>Simulator.</b> temtwin (package <i>temtwin 0.1.0</i>, <i>cab-ucf/tem_sim</i>) was run from the '
                   'hackathon Python environment. Scenes use 80–300 kV electrons, spherical aberration Cs = 1.0 mm, '
                   'λ(80 kV) = 0.004176 nm, extended Scherzer defocus Δf<sub>Sch</sub> ≈ −77.5 nm. The demo micrographs are '
                   '512 × 512 px, 102 nm across (0.2 nm/px), acquired at 100 kx and 4 s; they correspond to train specimens '
                   'S12 (single-walled), S7 (few-walled) and S4 (multi-walled).'))
    story.append(P('<b>Eval dataset.</b> <i>tem_cnt_data/eval/</i> contains 25 TOML specimens (S1–S25) from syntheses other '
                   'than train; each file begins with a reactor-log line (catalyst, temperature, feed, time) and encodes '
                   'single-, double-, few- and multi-walled tube populations on holey carbon. Our temtwin runs used eval-S1 '
                   '(tube populations 1.2 nm/1-wall, 1.6 nm/2-wall, 4.4 nm/2-wall nominal) and eval-S3 (2.6 and 9.3 nm).'))
    story.append(P('<b>Imaging recipe for the artifact runs.</b> Defocus and tilt series: 200 kV, 100 kx, C2 = 21.2, 4 s '
                   'exposures. Beam series: eval-S3 at 80 kx, 300 kV / C2 = 21.2 with 2 s frames (the camera full well of '
                   '10,000 e/px saturates on longer 300 kV exposures), 80 kV control at C2 = 21.0, 4 s frames, and an 80 kV '
                   'contamination series at C2 = 21.0 with the LN2 trap off. All runs used a 384 × 384 px detector. Apparent '
                   'diameters were extracted with the workspace detector (<i>solution/measure.py</i>) on each acquired frame; '
                   'ground-truth tube outer diameters come from <i>truth.tubes()</i>.'))
    story.append(Spacer(1, 1 * mm))

    # ---------------- Defocus section ----------------
    story.append(P('3. Defocus / Fresnel fringes', h1))
    story.append(P('<b>Visual effect.</b> Extra bright and dark Fresnel fringes run parallel to the true carbon walls, '
                   'inside and outside the projected shell. Their spacing and contrast depend on the objective defocus '
                   'Δf and on the CTF χ(q) = πλq²(Δf + ½Csλ²q²), so the fringe pair that a detector locks onto is not the '
                   'true geometric wall pair. The Fresnel length ℓ<sub>F</sub> = √(λ|Δf − Δf<sub>Sch</sub>|) is '
                   '0.23 / 0.39 / 0.46 nm at −65 / −42 / −28 nm — sub-nanometre, but comparable to SWCNT diameters, so '
                   'the bias is fractional for thin tubes and small for thick ones.'))
    if (OUT / 'fig_defocus_series.png').exists():
        fig(story, OUT / 'fig_defocus_series.png',
            'Figure 1. eval-S1 5.7 nm tube imaged with temtwin at seven objective defocus values (200 kV, 100 kx, 4 s per frame). '
            'The fringe pattern around the walls changes with defocus.', width_mm=178, max_h_mm=62)
    focus_rows = [['Defocus Δf (nm)', 'Detector apparent diameters (nm)', 'Confidence', 'Detections']]
    if ft.get('defocus'):
        for df in ft['defocus']['foci_nm']:
            ms = ft['defocus']['measurements'].get(str(df), [])
            ds = ', '.join(fmt(m['diameter_nm']) for m in ms) if ms else '—'
            cs = ', '.join(fmt(m['confidence']) for m in ms) if ms else '—'
            focus_rows.append([f'{df:+d}', ds, cs, str(len(ms))])
    story.append(table(focus_rows, col_widths=[28 * mm, 72 * mm, 36 * mm, 28 * mm]))
    story.append(P('Table 1. Detector output on the eval-S1 tube as a function of defocus (true outer diameter '
                   f'{fmt(ft.get("true_outer_nm", 5.69))} nm). The detector can lock onto more than one fringe pair per frame; '
                   'values therefore change with defocus even though the true tube is unchanged.', small))
    story.append(P('<b>Observation and impact.</b> Figure 1 shows the Fresnel fringes changing with defocus on the same '
                   'tube. Across the underfocus series (−20 to −140 nm) the detector reports paired-fringe widths of about '
                   '3.1–3.8 nm against a true outer diameter of 5.69 nm — an underestimate caused by locking onto the inner '
                   'fringe pair. At +42 nm overfocus the contrast reverses into a single broad dark band and the detector '
                   'reports 17.04 nm (confidence 0.52) — roughly a 3× overestimate from the outer fringe. In the existing '
                   'evaluation benchmark the defocus-aware active policy reduced the mean Wasserstein-1 error across the 25 '
                   'eval specimens from 1.697 nm (fixed imaging) to 1.499 nm — an 11.7% improvement — largely by targeting '
                   'the correct defocus for the tube population.'))
    story.append(P('<b>Mitigation.</b> Use CTF-aware width inversion (calibrate apparent → true diameter at the chosen Δf), '
                   'hold the measurement defocus consistent (e.g. −42 nm BALANCED, −28 nm THIN, −65 nm WIDE in the '
                   'hackathon solution), and avoid measuring tube walls at defocus values where fringe contrast is inverted.'))

    # ---------------- Beam damage section ----------------
    story.append(PageBreak())
    story.append(P('4. Beam damage (knock-on) and contamination', h1))
    story.append(P('<b>Visual effect.</b> Knock-on displacement removes carbon atoms when the electron energy exceeds the '
                   'displacement threshold: walls break, brighten or vanish, and tubes can shrink or collapse. Independently, '
                   'beam-induced contamination deposits amorphous carbon on the illuminated area (slowed 10× by the LN2 cold '
                   'trap), thickening the apparent wall.'
                   ))
    if (OUT / 'fig_damage_series.png').exists():
        fig(story, OUT / 'fig_damage_series.png',
            'Figure 2. eval-S3 ~9.2 nm three-walled tube under beam exposure. Top row: 300 kV, 2 s frames 1, 4, 8, 16 and 24 '
            '(2–48 s cumulative). Middle row: 80 kV control with the LN2 cold trap on. Bottom row: 80 kV with the cold trap '
            'off, where beam-induced contamination builds an amorphous carbon layer on the tube.', width_mm=172, max_h_mm=105)

    # dose baselines: the observed dose readout is cumulative over the session
    dose_base = {'series_300kV': 0.0}
    if dm.get('series_300kV'):
        dose_base['series_80kV'] = dm['series_300kV'][-1].get('dose_e_m2', 0.0)
    if dm.get('series_80kV'):
        dose_base['series_contam'] = dm['series_80kV'][-1].get('dose_e_m2', dose_base.get('series_80kV', 0.0))

    def series_table(key, label):
        rs = dm.get(key, [])
        if not rs:
            return []
        base = dose_base.get(key, 0.0)
        data = [['Cumulative exposure (s)', 'Series dose (e/Å²)', 'Mean counts', 'Noise σ', 'Detector diameter(s) (nm)', 'Conf.']]
        for r in rs:
            m = r.get('measured', [])
            ds = ', '.join(fmt(x['diameter_nm']) for x in m) if m else '—'
            cs = ', '.join(fmt(x['confidence']) for x in m) if m else '—'
            dose = (r.get('dose_e_m2', float('nan')) - base) / 1e20
            dose_txt = fmt(dose, 0) if dose > 0.5 else '<1'
            data.append([fmt(r.get('cumulative_exposure_s', 0), 0), dose_txt, fmt(r['mean'], 1),
                         fmt(r['std'], 2), ds, cs])
        return data

    for key, label in [('series_300kV', '300 kV beam-exposure series on eval-S3 (cold trap on)'),
                       ('series_80kV', '80 kV control series (cold trap on)'),
                       ('series_contam', '80 kV contamination series (cold trap off)')]:
        data = series_table(key, label)
        if data:
            story.append(KeepTogether([
                P(label, h2),
                table(data, col_widths=[24 * mm, 22 * mm, 22 * mm, 18 * mm, 60 * mm, 24 * mm], font_size=7.6),
                Spacer(1, 1.5 * mm)]))
    story.append(P('<b>Observation and impact.</b> At 300 kV the cumulative series dose rose from about 600 to 14,400 e/Å² '
                   'over 48 s. The detector diameter drifted from 7.92 nm to 8.05–8.08 nm (about +2%) and the '
                   'image noise grew (σ 56.5 → 62.2 counts) while the walls visibly degrade in Figure 2 (top row). At 80 kV '
                   'carbon knock-on is below threshold in temtwin, so that series acts as a control: detector diameter stayed '
                   'at 8.0–8.1 nm across 96 s of exposure and noise barely changed (σ 10.4 → 10.9). With the cold trap off, '
                   'beam-induced contamination did not shift the detector diameter measurably over 124 s (8.02–8.13 nm), '
                   'although the wall contrast and background did evolve; longer dosing would be needed to build a measurable '
                   'amorphous carbon skin. The measured diameter therefore depends on when in the exposure history the frame '
                   'is taken and on the accelerating voltage.'))
    story.append(P('<b>Mitigation.</b> Image early in a series, keep the total dose low, use 80 kV (below the carbon '
                   'knock-on threshold) where resolution permits, keep the LN2 cold trap on, and fit a time/dose trend so '
                   'late-frame shrinkage or contamination growth is not folded into the diameter distribution.'))

    # ---------------- Amorphous film ----------------
    story.append(P('5. Amorphous support film', h1))
    story.append(P('<b>Visual effect.</b> The holey/amorphous carbon support produces a granular phase-contrast background '
                   '("salt-and-pepper" noise) that overlaps the tube. For weakly scattering SWCNTs below ~2 nm the wall '
                   'contrast is comparable to the background fluctuations, so edges vanish into the noise.'))
    if (OUT / 'fig_demo_images.png').exists():
        fig(story, OUT / 'fig_demo_images.png',
            'Figure 3. Demo dataset micrographs (tem_cnt_data/demo): single-walled (left), few-walled (middle) and '
            'multi-walled (right) CNTs on amorphous carbon, with 20 nm scale bars.', width_mm=178, max_h_mm=75)
    if am:
        data = [['Image', 'BG median', 'BG σ', 'Rel. noise', 'Wall contrast', 'CNR*', 'Dets']]
        for r in am:
            data.append([r['label'], fmt(r['background_median'], 1), fmt(r['background_std'], 1),
                         f'{fmt(r["background_rel_noise_pct"], 1)}%', fmt(r['wall_contrast'], 1),
                         fmt(r['cnr_darkest_0.5pct'], 2), str(len(r['measure_detections']))])
        story.append(KeepTogether([
            table(data, col_widths=[63 * mm, 21 * mm, 16 * mm, 18 * mm, 21 * mm, 14 * mm, 21 * mm], font_size=7.6),
            P('Table 2. Background noise and wall contrast measured on the demo micrographs and on eval-S1 temtwin '
              'frames. *CNR is the darkest-0.5% wall contrast divided by background σ. Detections (Dets) are the output of '
              'the workspace detector on the raw frame.', small)]))
    story.append(P('<b>Observation and impact.</b> The demo images (Figure 3) show the granular support film clearly: '
                   'relative background noise is 26.7% (single.png), 38.7% (few.png) and 25.9% (multi.png), and the '
                   'darkest-0.5% wall CNR is comparable for single- and multi-walled tubes (3.75 vs 3.87; 2.59 for few.png). '
                   'The raw detector reports 4, 1 and 6 diameters respectively. The decisive effect is on the weakest '
                   'scatterers: in the eval-S1 temtwin frames the ~0.9 nm SWCNT at 80 kV/4 s produced no detector detection '
                   'at all, whereas the 5.7 nm multi-walled tube at 200 kV/4 s was detected. The evaluation benchmark reflects '
                   'the same bias: only 37 of 76 active-policy detections pass the confidence floor into the diameter '
                   'distribution, and 13 of 25 specimens received no confidence-filtered update at all.'))
    story.append(P('<b>Mitigation.</b> Raise dose/magnification for thin tubes where damage allows, use visibility-weighted '
                   'CDF updates (inverse-detection-probability weighting) so faint thin tubes are not silently dropped, '
                   'and prefer acquisition conditions that maximize wall contrast against the support film.'))

    # ---------------- Tilt ----------------
    story.append(P('6. Projection and tilt', h1))
    story.append(P('<b>Visual effect.</b> Bundled tubes overlap in projection, making walls from different tubes hard to '
                   'separate. When the stage or beam is tilted, tubes leave the focal plane: one end is closer to focus than '
                   'the other, producing a focus gradient along the same tube and shifting the edge contrast from one end to '
                   'the other.'))
    if (OUT / 'fig_tilt_series.png').exists():
        fig(story, OUT / 'fig_tilt_series.png',
            'Figure 4. eval-S1 tube at stage tilt 0°, 3°, 6° and 11° (temtwin, 200 kV, 100 kx, 4 s, Δf = −80 nm). '
            'Tilt moves part of the tube out of the focal plane.', width_mm=178, max_h_mm=62)
    if ft.get('tilt'):
        trows = [['Stage tilt (rad)', 'Stage tilt (deg)', 'Detector apparent diameters (nm)', 'Confidence', 'Detections']]
        for ta in ft['tilt']['tilts_rad']:
            ms = ft['tilt']['measurements'].get(str(ta), [])
            ds = ', '.join(fmt(m['diameter_nm']) for m in ms) if ms else '—'
            cs = ', '.join(fmt(m['confidence']) for m in ms) if ms else '—'
            trows.append([f'{ta:.2f}', f'{np.degrees(ta):.1f}', ds, cs, str(len(ms))])
        story.append(table(trows, col_widths=[25 * mm, 25 * mm, 64 * mm, 34 * mm, 22 * mm]))
        story.append(P('Table 3. Detector output for the eval-S1 tube as a function of stage tilt.', small))
    story.append(P('<b>Observation and impact.</b> At 0° tilt the detector found three wall segments of 3.44–3.80 nm on '
                   'the eval-S1 tube. At 3° (0.05 rad) the tube shifted and defocused across the frame, and the detector '
                   'returned six fragmented widths from 2.04 to 4.78 nm. At 6° and 11° the tube had left the focal plane: '
                   'its contrast disappeared into the background and no diameters were returned (Figure 4, Table 3). The demo '
                   'few.png and multi.png micrographs show the projection half of the problem: multiple tubes and walls '
                   'overlap in the same column, and the detector reports six apparent diameters (6.7–16.2 nm) for the '
                   'multi-walled bundle (2.59 CNR) and one (6.91 nm) for the few-walled tube. In the evaluation benchmark, '
                   '5 of 80 detections are length-censored because the tube leaves the field or becomes too faint to trace — '
                   'the same failure mode produced by tilt.'))
    story.append(P('<b>Mitigation.</b> Keep the stage at zero tilt for diameter measurements, use multi-frame stage scans and '
                   'angle/position clustering to reject overlapping bundles, and down-weight partially visible or censored '
                   'tubes rather than treating them as full-length measurements.'))

    # ---------------- Benchmark context ----------------
    story.append(P('7. Benchmark context from the existing eval dataset', h1))
    story.append(P('The existing evaluation outputs in <i>output/results_data/benchmark_summary.json</i> and '
                   '<i>solution/results/benchmark/</i> cover the same 25 public specimens (S1–S25) with a 12-frame budget per '
                   'policy. Lower Wasserstein-1 (W1) distance is better.'))
    if (OUT / 'fig_benchmark.png').exists():
        fig(story, OUT / 'fig_benchmark.png',
            'Figure 5. Existing eval-dataset benchmark: mean final W1 by policy (left) and per-specimen W1 (right), '
            'recomputed from benchmark_summary.json.', width_mm=170, max_h_mm=56)
    if bench:
        pp = bench.get('per_policy', {})
        brows = [['Policy', 'Mean final W1 (nm)', 'Median W1 (nm)', 'Min (nm)', 'Max (nm)', 'Specimens']]
        for pol in ['active', 'fixed', 'prior']:
            if pol in pp:
                d = pp[pol]
                brows.append([pol, fmt(d['mean_w1_nm'], 3), fmt(d.get('median_w1_nm', 0), 3),
                              fmt(d.get('min_w1_nm', 0), 3), fmt(d.get('max_w1_nm', 0), 3), str(d.get('n_specimens', 25))])
        story.append(table(brows, col_widths=[26 * mm, 34 * mm, 30 * mm, 22 * mm, 22 * mm, 26 * mm]))
        story.append(P('Table 4. Reported benchmark scores for the 25 eval specimens (from benchmark_summary.json).', small))
    story.append(P('<b>Interpretation.</b> The active defocus-aware policy achieves a mean W1 of 1.499 nm versus 1.697 nm for '
                   'fixed high-magnification imaging and 1.700 nm for the reactor-log prior, while using 20.86 s of instrument '
                   'time versus 36.80 s for fixed imaging. This is consistent with the artifact observations above: correct '
                   'defocus selection reduces Fresnel bias, and confidence/visibility handling limits the influence of thin '
                   'tubes obscured by the amorphous support film.'))

    # ---------------- Limitations ----------------
    story.append(P('8. Limitations and reproducibility', h1))
    story.append(B('temtwin run times vary with the view cache: changing defocus, tilt, accelerating voltage or dose epoch triggers '
                   'a fresh multislice bake (tens of seconds wall time per change), while repeat exposures at a cached view '
                   'take fractions of a second. The instrument clock (scope.t) advances by the exposure and motion times, not by '
                   'wall-clock time.'))
    story.append(B('The tube sample in eval-S1 is a 5.7 nm outer-diameter segment from a mixed population; the detector can '
                   'report multiple fringe pairs per frame, so apparent diameters in Tables 1 and 3 are detector outputs, not '
                   'ground-truth diameters.'))
    story.append(B('The 300 kV knock-on and contamination series probe temtwin\'s damage model; at 80 kV carbon knock-on is '
                   'below the model threshold, so that series is a control. Runtime available limited the total simulated dose.'))
    story.append(B('The benchmark numbers are from the archived 25-specimen eval outputs in the workspace; the encrypted '
                   'held-out test set was not used.'))
    story.append(P('Generated files (in <i>output/artifact_report/</i>): <i>run_focus_tilt.py</i>, <i>run_damage.py</i>, '
                   '<i>run_amorphous.py</i>, <i>build_report_pdf.py</i>, result JSON files and figures referenced above. '
                   'This PDF: <i>output/TEM_Twin_Artifacts_Report.pdf</i>.', small))

    doc = SimpleDocTemplate(str(PDF), pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                            topMargin=16 * mm, bottomMargin=18 * mm,
                            title='TEM Imaging Artifacts and CNT Diameter Measurement — temtwin study',
                            author='autonomous-tem-cnt-3.6')
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    print('wrote', PDF)


if __name__ == '__main__':
    main()
