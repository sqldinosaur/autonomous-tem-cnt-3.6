# Results summary video

`CNT_3_6_Results_Summary.mp4` — a ~2 minute narrated summary of the headline results
for Task 3.6, covering the four TEM imaging artefacts, the detector comparison, the
learning loop, and the final benchmark numbers. 1920×1080, 30 fps, British-English
narration (Kokoro `bm_lewis`).

## Slides

| Slide | Topic | Source of the numbers |
|---|---|---|
| 1 | Title | `tem_cnt_data/demo` micrographs |
| 2 | The four artefacts | `docs/ARTIFACTS.md`, `output/artifact_report/` |
| 3 | Defocus / Fresnel fringes | `output/artifact_report/focus_tilt_results.json` |
| 4 | Beam damage and contamination | `output/artifact_report/damage_results.json` |
| 5 | Amorphous support film | `output/artifact_report/amorphous_stats.json` |
| 6 | Projection and tilt | `output/artifact_report/focus_tilt_results.json` |
| 7 | Detector comparison | `output/results_data/physics_benchmark.json` |
| 8 | The learning loop | `solution/prior.py`, `agent.py`, `physics.py` |
| 9 | Benchmark convergence | `solution/results/benchmark/trace.csv` |
| 10 | Where the agent wins hardest | `solution/results/benchmark/trace.csv` |
| 11 | Headline figures | `solution/results/benchmark/` |

## Rebuilding

```sh
python figures.py       # dark-themed figures -> assets/
python slides.py        # 1920x1080 slides    -> frames/
python build_video.py   # narration + mux     -> CNT_3_6_Results_Summary.mp4
```

`figures.py` rebuilds every chart and micrograph montage from the original sources —
the archived temtwin frames in `output/artifact_report/*.npz`, the demo micrographs
and `solution/results/benchmark/trace.csv` — in the deck's dark palette. The
white-background report figures in `output/visualisations/` are deliberately *not*
reused: they are page figures with small type and read as bright rectangles on a dark
slide. Note that the `.npz` frame dumps are gitignored, so `figures.py` needs the
artefact runs (`output/artifact_report/run_*.py`) to have been executed locally;
`assets/` is committed so `slides.py` works from a clean clone.

`build_video.py` needs `kokoro-onnx`, `soundfile` and `imageio-ffmpeg`, plus the
Kokoro model files in `~/.cache/kokoro/` (`kokoro-v1.0.onnx` and `voices-v1.0.bin`,
from the kokoro-onnx releases page). The narration text lives in `SCRIPT`; per-segment
timings are written to `build/timings.json`.

`samples/voice_options.mp3` is the A–F voice comparison used to choose the narrator.
