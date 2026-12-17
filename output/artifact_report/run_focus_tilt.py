"""Defocus and tilt series on an eval specimen with temtwin (artifact report)."""
import json, time, sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import temtwin

sys.path.insert(0, '/Users/dineshkrishnakumar/Documents/Default Project/autonomous-tem-cnt-3.6-main/solution')
from measure import measure

DATA = '/Users/dineshkrishnakumar/repositories/cab-ucf/tem_cnt_data/eval/'
OUT = '/Users/dineshkrishnakumar/Documents/Default Project/autonomous-tem-cnt-3.6-main/output/artifact_report/'

N = 384
SETTINGS = dict(mag=100000, c2=21.2, ht=200000, beam_blank=0, mode=0, stem=0, cold_trap=1.0)


def open_eval(name):
    txt = open(DATA + name + '.toml').read()
    return temtwin.open('eval-' + name, samples=[txt], n=N)


def set_base(scope, focus_nm=-80, tilt_a=0.0):
    scope.set({
        'mag': 100000, 'c2': 21.2, 'ht': 200000, 'mode': 0, 'stem': 0,
        'cold_trap': 1.0, 'beam.blank': 0,
        'obj.focus': focus_nm * 1e-9, 'stage.a': tilt_a,
    })


def acquire(scope, exposure=4.0):
    t0 = time.time()
    f = scope.acquire(exposure)
    return f, time.time() - t0


def main():
    scope, truth = open_eval('S1')
    meta = json.load(open(OUT + 'explore_S1_thick.json'))
    a = np.array(meta['a'])[:2] * 1e-9
    b = np.array(meta['b'])[:2] * 1e-9
    mid = (a + b) / 2
    scope.move_to(float(mid[0]), float(mid[1]), dt=0.1)

    results = {'sample': 'eval-S1', 'true_outer_nm': meta['true_outer_nm'], 'walls': meta['walls'],
               'settings': {'n': N, 'mag': 100000, 'c2': 21.2, 'ht': 200000, 'exposure_s': 4.0}}

    # ---- defocus series ----
    foci = [-20, -42, -65, -80, -100, -140, 42]
    frames = {}
    measurements = {}
    timings = {}
    for df in foci:
        set_base(scope, focus_nm=df)
        f, dt = acquire(scope)
        frames[df] = f.data
        timings[str(df)] = round(dt, 2)
        tubes = measure(f.data, f.dx * 1e9)
        measurements[str(df)] = [
            {'diameter_nm': round(m.diameter_nm, 3), 'confidence': round(m.confidence, 3),
             'length_nm': round(m.visible_length_nm, 2)} for m in tubes
        ]
        print('focus', df, 'wall_s', round(dt, 1), 'mean', round(float(f.data.mean()), 1),
              'std', round(float(f.data.std()), 2), 'meas', [(round(m.diameter_nm, 2), round(m.confidence, 2)) for m in tubes], flush=True)
    results['defocus'] = {'foci_nm': foci, 'measurements': measurements, 'wall_s': timings}
    np.savez_compressed(OUT + 'defocus_frames.npz', **{str(k): v for k, v in frames.items()})

    fig, axs = plt.subplots(1, len(foci), figsize=(2.6 * len(foci), 3.0))
    for ax, df in zip(axs, foci):
        img = frames[df]
        ax.imshow(img, cmap='gray', vmin=np.percentile(img, 5), vmax=np.percentile(img, 95))
        ax.set_title(f'{df:+d} nm', fontsize=9)
        ax.axis('off')
    fig.suptitle('eval-S1, 5.7 nm tube: defocus series (200 kV, 100 kx, 4 s)', fontsize=10)
    fig.tight_layout()
    fig.savefig(OUT + 'fig_defocus_series.png', dpi=150)
    plt.close(fig)

    # ---- tilt series ----
    tilts = [0.0, 0.05, 0.10, 0.20]
    tframes = {}
    tmeasure = {}
    for ta in tilts:
        set_base(scope, focus_nm=-80, tilt_a=ta)
        f, dt = acquire(scope)
        tframes[ta] = f.data
        tubes = measure(f.data, f.dx * 1e9)
        tmeasure[str(ta)] = [
            {'diameter_nm': round(m.diameter_nm, 3), 'confidence': round(m.confidence, 3),
             'length_nm': round(m.visible_length_nm, 2)} for m in tubes
        ]
        print('tilt', ta, 'rad', 'wall_s', round(dt, 1), 'mean', round(float(f.data.mean()), 1),
              'std', round(float(f.data.std()), 2), flush=True)
    results['tilt'] = {'tilts_rad': tilts, 'measurements': tmeasure}
    np.savez_compressed(OUT + 'tilt_frames.npz', **{str(k): v for k, v in tframes.items()})

    fig, axs = plt.subplots(1, len(tilts), figsize=(2.6 * len(tilts), 3.0))
    for ax, ta in zip(axs, tilts):
        img = tframes[ta]
        ax.imshow(img, cmap='gray', vmin=np.percentile(img, 5), vmax=np.percentile(img, 95))
        ax.set_title(f'{np.degrees(ta):.0f} deg', fontsize=9)
        ax.axis('off')
    fig.suptitle('eval-S1: stage tilt series (same tube, -80 nm)', fontsize=10)
    fig.tight_layout()
    fig.savefig(OUT + 'fig_tilt_series.png', dpi=150)
    plt.close(fig)

    with open(OUT + 'focus_tilt_results.json', 'w') as fh:
        json.dump(results, fh, indent=2)
    print('DONE focus+tilt', flush=True)


if __name__ == '__main__':
    main()
