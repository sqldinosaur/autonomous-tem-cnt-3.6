# Results summary video

`CNT_3_6_Results_Summary.mp4` — a ~2 minute narrated summary of the headline results
for Task 3.6, covering the four TEM imaging artefacts, the detector comparison, the
learning loop, and the final benchmark numbers.

## Contents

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
| 9 | Benchmark result | `output/results_data/benchmark_summary.json` |
| 10 | Headline figures | `solution/results/benchmark/` |

## Rebuilding

```sh
python slides.py        # renders frames/*.png at 1920x1080
python build_video.py   # synthesises narration and muxes the MP4
```

`slides.py` needs matplotlib and reuses the figures already in `output/artifact_report/`
and `output/visualisations/`. `build_video.py` needs `kokoro-onnx`, `soundfile` and
`imageio-ffmpeg`, plus the Kokoro model files in `~/.cache/kokoro/`
(`kokoro-v1.0.onnx` and `voices-v1.0.bin`, from the kokoro-onnx releases page).

The narration text lives in `SCRIPT` inside `build_video.py`; per-segment timings are
written to `build/timings.json`.
