"""Beam exposure series on an eval specimen: knock-on damage and contamination.

300 kV series uses short 2 s frames (camera full well is 10,000 e/px, so longer
single exposures saturate at this brightness); 80 kV control and contamination
series use the dimmer 80 kV beam at c2 = 21.0.
"""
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


def find_tube(truth, dmin_nm, dmax_nm, box=25e-6, step=4e-6):
    for x in np.arange(-box, box + 1e-12, step):
        for y in np.arange(-box, box + 1e-12, step):
            for t in truth.tubes(x - 2e-6, y - 2e-6, x + 2e-6, y + 2e-6):
                d = t['outer'] * 1e9
                if dmin_nm <= d <= dmax_nm and t['length'] > 40e-9:
                    return t
    return None


def series(scope, label, exposures, snap_at, mode='frames'):
    """mode 'frames': exposures is a single exposure repeated n times; snap_at = frame numbers.
    mode 'cumulative': exposures is a list of exposure durations; snap_at = indices."""
    frames, rows = {}, []
    t_start = scope.t
    if mode == 'frames':
        nframes, exp = exposures
        cumulative = 0.0
        for i in range(1, nframes + 1):
            cumulative += exp
            t0 = time.time()
            f = scope.acquire(exp)
            wall = time.time() - t0
            if i in snap_at:
                frames[i] = f.data.copy()
                tubes = measure(f.data, f.dx * 1e9)
                rows.append({
                    'frame': i, 'cumulative_exposure_s': round(cumulative, 1),
                    'instrument_s': round(scope.t - t_start, 1),
                    'dose_e_m2': float(f.console.get('obs.dose_here', float('nan'))),
                    'mean': round(float(f.data.mean()), 2), 'std': round(float(f.data.std()), 3),
                    'wall_s': round(wall, 2),
                    'measured': [{'diameter_nm': round(m.diameter_nm, 3), 'confidence': round(m.confidence, 3),
                                  'length_nm': round(m.visible_length_nm, 2)} for m in tubes],
                })
                print(label, i, rows[-1]['cumulative_exposure_s'], 'dose', f'{rows[-1]["dose_e_m2"]:.2e}',
                      'mean', rows[-1]['mean'], 'std', rows[-1]['std'], 'wall', rows[-1]['wall_s'],
                      'meas', [(m['diameter_nm'], m['confidence']) for m in rows[-1]['measured']], flush=True)
    else:
        cumulative = 0.0
        for idx, exp in enumerate(exposures):
            cumulative += exp
            t0 = time.time()
            f = scope.acquire(exp)
            wall = time.time() - t0
            if idx in snap_at:
                frames[idx] = f.data.copy()
                tubes = measure(f.data, f.dx * 1e9)
                rows.append({
                    'frame': idx, 'cumulative_exposure_s': round(cumulative, 1),
                    'instrument_s': round(scope.t - t_start, 1),
                    'dose_e_m2': float(f.console.get('obs.dose_here', float('nan'))),
                    'mean': round(float(f.data.mean()), 2), 'std': round(float(f.data.std()), 3),
                    'wall_s': round(wall, 2),
                    'measured': [{'diameter_nm': round(m.diameter_nm, 3), 'confidence': round(m.confidence, 3),
                                  'length_nm': round(m.visible_length_nm, 2)} for m in tubes],
                })
                print(label, idx, rows[-1]['cumulative_exposure_s'], 'dose', f'{rows[-1]["dose_e_m2"]:.2e}',
                      'mean', rows[-1]['mean'], 'std', rows[-1]['std'], 'wall', rows[-1]['wall_s'],
                      'meas', [(m['diameter_nm'], m['confidence']) for m in rows[-1]['measured']], flush=True)
    return frames, rows


def main():
    txt = open(DATA + 'S3.toml').read()
    scope, truth = temtwin.open('eval-S3', samples=[txt], n=N)
    tube = find_tube(truth, 7.0, 13.0)
    if tube is None:
        raise SystemExit('no tube found')
    a = np.array(tube['a'])[:2]
    b = np.array(tube['b'])[:2]
    mid = (a + b) / 2
    scope.move_to(float(mid[0]), float(mid[1]), dt=0.1)
    print('tube outer nm', round(tube['outer'] * 1e9, 2), 'walls', len(tube['walls']), flush=True)

    results = {'sample': 'eval-S3', 'true_outer_nm': round(tube['outer'] * 1e9, 3),
               'walls': len(tube['walls']), 'n': N}

    # --- 300 kV knock-on series: 24 x 2 s frames ---
    scope.set({'mag': 80000, 'c2': 21.2, 'ht': 300000, 'mode': 0, 'stem': 0,
               'obj.focus': -80e-9, 'cold_trap': 1.0, 'beam.blank': 0})
    frames300, rows300 = series(scope, '300kV', (24, 2.0), {1, 2, 4, 8, 12, 16, 24}, mode='frames')
    results['series_300kV'] = rows300

    # --- 80 kV control: dimmer beam, c2 = 21.0, 24 x 4 s frames ---
    scope.set({'ht': 80000, 'c2': 21.0})
    frames80, rows80 = series(scope, '80kV', (24, 4.0), {1, 2, 4, 8, 12, 16, 24}, mode='frames')
    results['series_80kV'] = rows80

    # --- 80 kV contamination series, cold trap off ---
    scope.set({'cold_trap': 0.0})
    frames_cont, rows_cont = series(scope, 'contam', [4, 8, 16, 32, 64], {0, 1, 2, 3, 4}, mode='cumulative')
    results['series_contam'] = rows_cont

    np.savez_compressed(OUT + 'damage_frames.npz',
                        **{f'kv300_{k}': v for k, v in frames300.items()},
                        **{f'kv80_{k}': v for k, v in frames80.items()},
                        **{f'cont_{k}': v for k, v in frames_cont.items()})

    fig, axs = plt.subplots(3, 5, figsize=(13, 8))
    panels = [
        ('300 kV (knock-on)', frames300, [1, 4, 8, 16, 24]),
        ('80 kV control (trap on)', frames80, [1, 4, 8, 16, 24]),
        ('80 kV, trap off (contamination)', frames_cont, [0, 1, 2, 3, 4]),
    ]
    for row, (lab, fr, keys) in enumerate(panels):
        for col in range(5):
            ax = axs[row, col]
            if col < len(keys) and keys[col] in fr:
                img = fr[keys[col]]
                ax.imshow(img, cmap='gray', vmin=np.percentile(img, 5), vmax=np.percentile(img, 95))
                ax.set_title(f'{lab}\nframe {keys[col]}', fontsize=7)
            ax.axis('off')
    fig.tight_layout()
    fig.savefig(OUT + 'fig_damage_series.png', dpi=150)
    plt.close(fig)

    with open(OUT + 'damage_results.json', 'w') as fh:
        json.dump(results, fh, indent=2)
    print('DONE damage', flush=True)


if __name__ == '__main__':
    main()
