"""Narrate the slides with a neural TTS voice and mux everything into an MP4."""
import json
import subprocess
from pathlib import Path

import numpy as np
import soundfile as sf
import imageio_ffmpeg
from kokoro_onnx import Kokoro

HERE = Path(__file__).resolve().parent
FRAMES = HERE / 'frames'
BUILD = HERE / 'build'
BUILD.mkdir(exist_ok=True)
MODELS = Path.home() / '.cache' / 'kokoro'
OUT_MP4 = HERE / 'CNT_3_6_Results_Summary.mp4'

VOICE = 'af_heart'
SPEED = 1.10
SR = 24000
LEAD_IN = 0.40
GAP = 0.30
TAIL = 1.00

# (slide, narration). Numbers are spelled out so the voice reads them naturally.
SCRIPT = [
    ('01_title',
     "Carbon nanotubes are only a few nanometres wide. And in the electron microscope, "
     "what you see is not quite what is there. Here is how we measured them anyway."),
    ('02_artefacts',
     "Four artefacts stand in the way. Defocus fringes, beam damage, the support film, and tilt. "
     "We measured how far each one pushes the answer."),
    ('03_defocus',
     "Start with defocus. Same tube, true diameter five point six nine nanometres. "
     "Underfocus, the detector reads three point one to three point eight. "
     "Overfocus, and it reads seventeen. A three fold error, from the optics alone."),
    ('04_damage',
     "Then beam damage. At three hundred kilovolts, forty eight seconds of dose moved the diameter "
     "by two percent and lifted the noise. At eighty kilovolts, below the knock on threshold, "
     "the same tube held steady."),
    ('05_film',
     "The amorphous carbon film adds twenty six to thirty nine percent background noise. "
     "A zero point nine nanometre single walled tube vanishes into it completely. Zero detections."),
    ('06_tilt',
     "And tilt. At zero degrees, three clean widths. At three degrees, the tube splinters into six false ones. "
     "By six degrees, it has left the focal plane."),
    ('07_detectors',
     "So we compared detectors, on identical frames. The baseline fringe detector scored one point five "
     "zero zero nanometres. C T F inversion alone barely moved it. But C T F widths, with inverse "
     "visibility weighting, reached one point four four four, from the same photons."),
    ('08_ml',
     "The learning sits in two places. A kernel regression turns each reactor log, catalyst, temperature, "
     "feed and time, into a full diameter distribution, trained on thirty three specimens. "
     "Then every detection updates it as a weighted empirical C D F, and the agent picks its own next shot."),
    ('09_results',
     "Across twenty five specimens, active imaging reached a Wasserstein error of one point four nine nine "
     "nanometres, against one point six nine seven for fixed imaging. Eleven point seven percent better, "
     "in forty three percent less time."),
    ('10_finale',
     "Best, or tied best, on twenty three of twenty five specimens. Twenty one seconds of instrument time "
     "instead of thirty seven. Smarter targeting beat more frames."),
]


def main():
    kokoro = Kokoro(str(MODELS / 'kokoro-v1.0.onnx'), str(MODELS / 'voices-v1.0.bin'))
    track = [np.zeros(int(LEAD_IN * SR), dtype=np.float32)]
    timings = []
    for slide, text in SCRIPT:
        samples, sr = kokoro.create(text, voice=VOICE, speed=SPEED, lang='en-us')
        samples = np.asarray(samples, dtype=np.float32)
        if sr != SR:
            raise SystemExit(f'unexpected sample rate {sr}')
        track.append(samples)
        track.append(np.zeros(int(GAP * SR), dtype=np.float32))
        seconds = len(samples) / SR + GAP
        timings.append({'slide': slide, 'seconds': round(seconds, 3),
                        'words': len(text.split())})
        print(f'{slide:14} {seconds:6.2f} s  {len(text.split()):3} words', flush=True)
    track.append(np.zeros(int(TAIL * SR), dtype=np.float32))
    audio = np.concatenate(track)
    peak = float(np.max(np.abs(audio))) or 1.0
    audio = (audio / peak) * 0.92
    wav = BUILD / 'narration.wav'
    sf.write(wav, audio, SR)

    timings[0]['seconds'] += LEAD_IN
    timings[-1]['seconds'] += TAIL
    total = sum(t['seconds'] for t in timings)
    print(f'total {total:.1f} s ({int(total // 60)}:{total % 60:04.1f})')
    (BUILD / 'timings.json').write_text(json.dumps(
        {'voice': VOICE, 'speed': SPEED, 'total_seconds': round(total, 2),
         'segments': timings}, indent=2) + '\n')

    concat = []
    for t in timings:
        concat.append(f"file '{FRAMES / (t['slide'] + '.png')}'")
        concat.append(f"duration {t['seconds']:.3f}")
    concat.append(f"file '{FRAMES / (timings[-1]['slide'] + '.png')}'")
    listing = BUILD / 'slides.txt'
    listing.write_text('\n'.join(concat) + '\n')

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    fade = max(0.0, total - 1.0)
    cmd = [ffmpeg, '-y', '-f', 'concat', '-safe', '0', '-i', str(listing),
           '-i', str(wav),
           '-filter_complex',
           f'[0:v]fps=30,format=yuv420p,fade=t=in:st=0:d=0.6,fade=t=out:st={fade:.2f}:d=1.0[v]',
           '-map', '[v]', '-map', '1:a',
           '-c:v', 'libx264', '-preset', 'slow', '-crf', '21',
           '-c:a', 'aac', '-b:a', '160k', '-movflags', '+faststart',
           '-shortest', str(OUT_MP4)]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    size_mb = OUT_MP4.stat().st_size / 1e6
    print(f'wrote {OUT_MP4} ({size_mb:.1f} MB)')


if __name__ == '__main__':
    main()
