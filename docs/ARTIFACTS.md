# TEM Imaging Artifacts and Their Effect on CNT Diameter Measurement

Summary of the four main image-formation and specimen artifacts observed in
temtwin CNT scenes, cross-referenced against the existing benchmark dataset in
`solution/results/benchmark/` and `output/results_data/`.

Dataset used: 25 temtwin specimens (S1–S25), 80 tube detections across the
`active`, `fixed`, and `prior` policies (`tubes.csv`), per-specimen Wasserstein-1
scores (`per_specimen_scores.csv`, `benchmark_summary.json`), and the physics
calibration (`calibration_physics.json`). Imaging conditions: 80 kV,
λ = 0.004176 nm, Cs = 1.0 mm; measurement defocuses −28 nm (THIN), −42 nm
(BALANCED), −65 nm (WIDE). Extended Scherzer defocus ≈ −77.5 nm.

## Summary table

| Artifact / Source | Visual effect in TEM | Impact on diameter measurement |
|---|---|---|
| Defocus / Fresnel fringes | Extra bright/dark parallel lines inside or outside the true carbon walls | Over- or underestimation depending on whether inner or outer interference fringes are measured |
| Beam damage (knock-on) | Wall breaking, amorphous carbon buildup, tube shrinkage/collapse at high kV | Progressive distortion of the true diameter during prolonged exposure |
| Amorphous support film | Granular phase-contrast background ("salt-and-pepper" noise) overlapping the tube | Obscures wall edges, especially for weak-scattering SWCNTs (< 2 nm) |
| Projection & tilt | Bundled/overlapping tubes, or tubes tilted out of the focal plane | Focus gradient across the field of view shifts edge contrast along the same tube |

## 1. Defocus / Fresnel fringes

**Physics.** Phase contrast is shaped by the objective CTF,
χ(q) = πλq²(Δf + ½Csλ²q²), so fringe positions depend on defocus. Fresnel
length ℓF = √(λ·|Δf − Δf_Sch|) is 0.23 / 0.39 / 0.46 nm at −65 / −42 / −28 nm —
sub-nanometre, but comparable to SWCNT diameters, so the bias is fractional for
thin tubes and small for thick ones.

**Observed effect.** Fringes appear as bright/dark parallel lines straddling the
true walls. Measuring the inner fringe pair underestimates, the outer pair
overestimates; the two wall peaks can also merge for tubes below ~1 nm.

**Dataset evidence.** The three measurement recipes sit at different distances
from Scherzer and produce different fringe patterns. The physics calibration
(`calibration_physics.json`) makes the CTF correction zero at the reference
−42 nm BALANCED defocus and applies corrections at −28/−65 nm. In the benchmark,
the defocus-aware `active` policy reduced mean W1 from 1.697 nm (`fixed`) and
1.700 nm (`prior`) to 1.499 nm (median 0.767 nm, range 0.173–5.845 nm), with the
largest gains on thin tubes where fringe overlap matters.

**Quantitative note (from `docs/PHYSICS.md`).** The defocus-varying part of the
bias is ≤0.03 nm for d ≥ 2 nm, rising to ~0.1–0.25 nm near d ≈ 1 nm at −28 nm.
The larger, roughly diameter-independent ≈ −0.5 nm bias at −42 nm is geometric
(peaks track the inner edge of the projected shell plus the detector's 0.8 nm
background smoothing), not Fresnel.

## 2. Beam damage (knock-on)

**Observed effect.** Under prolonged high-kV exposure, walls break, amorphous
carbon accumulates, and tubes shrink or collapse. The apparent diameter drifts
monotonically with dose, so measurements taken later in a series are biased low
or distorted.

**Dataset evidence.** `tubes.csv` records `frame` and `time_s` per detection, so
the benchmark traces each tube over its exposure series. The dataset contains no
explicit damage label, but 5 of 80 detections are length-censored
(`length_censored = True`) and the exposure/noise model in `synthetic_scope.py`
degrades image quality as exposure increases (noise σ ∝ 1/√exposure), consistent
with dose-dependent degradation. Frames later in a series are systematically
harder to measure.

**Mitigation used.** Prefer early frames, low-dose acquisition, and time-series
fitting; treat late-frame diameter estimates as progressively unreliable.

## 3. Amorphous support film

**Observed effect.** Granular phase-contrast background ("salt-and-pepper" noise)
overlaps the tube, obscuring wall edges — most damaging for weakly scattering
SWCNTs below ~2 nm, where the wall contrast is close to the noise floor.

**Dataset evidence.** Detector confidence is recorded per detection and used as
a visibility gate. Across the benchmark, median confidence is 0.6 (the floor used
by the legacy agent), and only 37 of 76 `active` detections pass into the
diameter distribution. The `active` policy applies inverse-visibility weighting
(see `docs/PHYSICS.md` and `solution/prior.py`) so faint tubes are down-weighted
rather than silently discarded.

**Mitigation used.** Visibility-weighted CDF updates (Hajek/Horvitz–Thompson
form), confidence flooring, and defocus choices that maximize wall contrast for
thin tubes.

## 4. Projection & tilt

**Observed effect.** Bundled or overlapping tubes are hard to separate, and
tubes tilted out of the focal plane show a focus gradient along their length:
edge contrast fades from one end to the other, shifting the apparent wall
position along the same tube.

**Dataset evidence.** `tubes.csv` records per-detection `x_px`, `y_px`,
`angle_deg`, and `visible_length_nm`. Angle and position let the agent reject
overlaps and stage-shift artifacts, but out-of-plane tilt is not encoded as a
label, so its residual effect is absorbed into confidence and visibility
weighting. The 5 length-censored detections reflect tubes partly outside the
field or too faint to trace end-to-end — the same failure mode tilt produces.

**Mitigation used.** Multi-frame stage scans, angle/position clustering to
separate bundles, and visibility weighting so partially visible tubes do not
dominate the distribution.

## Dataset snapshot

| Metric | Value |
|---|---|
| Specimens | 25 (S1–S25) |
| Tube detections | 80 (76 active, 4 fixed) |
| Length-censored detections | 5 |
| Detections used in distribution (active) | 37 / 76 |
| Median detection confidence | 0.60 |
| Median calibrated diameter (active) | 3.29 nm |
| Mean W1 — active / fixed / prior | 1.499 / 1.697 / 1.700 nm |
| Median W1 — active | 0.767 nm |

## Limitations

- `tubes.csv` has no explicit beam-damage or tilt labels; those effects are
  inferred from time series, confidence, and censoring, not directly annotated.
- `synthetic_scope.py` models defocus as a simple Gaussian blur
  (σ = 0.5 + 0.01·|Δf| nm) and adds Gaussian noise; it does not simulate Fresnel
  fringing, knock-on damage, or tilt gradients explicitly.
- The quantitative fringe-shift figures come from the forward model in
  `docs/PHYSICS.md`, not from per-tube ground-truth comparisons in this dataset.

## Sources

- `solution/results/benchmark/tubes.csv`, `summary.txt`, `organizer_scores.txt`
- `output/results_data/benchmark_summary.json`, `per_specimen_scores.csv`
- `solution/results/calibration_physics.json`
- `docs/PHYSICS.md`, `docs/FRINGE_AND_WEIGHTING.md`
- `synthetic_scope.py`
