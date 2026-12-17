"""Amorphous support film / contrast analysis for the artifact report."""
import json, sys
import numpy as np
from PIL import Image
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

DEMO = '/Users/dineshkrishnakumar/repositories/cab-ucf/tem_cnt_data/demo/'
OUT = '/Users/dineshkrishnakumar/Documents/Default Project/autonomous-tem-cnt-3.6-main/output/artifact_report/'
sys.path.insert(0, '/Users/dineshkrishnakumar/Documents/Default Project/autonomous-tem-cnt-3.6-main/solution')
from measure import measure


def load_png(path):
    return np.asarray(Image.open(path).convert('L'), dtype=float)


def stats(img, bg_box, label, px_nm=0.2):
    y0, y1, x0, x1 = bg_box
    bg = img[y0:y1, x0:x1]
    bg_med = float(np.median(bg))
    bg_std = float(np.std(bg))
    # tube signal: darkest 0.5% of pixels (walls) vs background
    dark = float(np.percentile(img, 0.5))
    contrast = bg_med - dark
    cnr = contrast / bg_std
    tubes = measure(img, px_nm)
    return {
        'label': label, 'background_median': round(bg_med, 1),
        'background_std': round(bg_std, 2), 'background_rel_noise_pct': round(100 * bg_std / bg_med, 2),
        'dark_percentile': round(dark, 1), 'wall_contrast': round(contrast, 1),
        'cnr_darkest_0.5pct': round(cnr, 2),
        'measure_detections': [{'diameter_nm': round(m.diameter_nm, 2), 'confidence': round(m.confidence, 2)}
                               for m in tubes],
    }


def main():
    rows = []
    imgs = {}
    for name, box in [('single', (20, 120, 380, 480)), ('few', (350, 480, 20, 160)), ('multi', (20, 120, 20, 140))]:
        img = load_png(DEMO + name + '.png')
        imgs[name] = img
        rows.append(stats(img, box, f'demo/{name}.png'))

    for path, label in [(OUT + 'explore_S1_thin.npy', 'temtwin eval-S1 SWCNT ~0.9 nm (80 kV, 4 s)'),
                        (OUT + 'test_200kv.npy', 'temtwin eval-S1 MWCNT 5.7 nm (200 kV, 4 s)')]:
        try:
            img = np.load(path)
            rows.append(stats(img, (0, 80, 0, 80), label, px_nm=0.2))
        except FileNotFoundError:
            pass

    with open(OUT + 'amorphous_stats.json', 'w') as fh:
        json.dump(rows, fh, indent=2)

    # figure: demo images with scale bars + labels
    fig, axs = plt.subplots(1, 3, figsize=(12, 4.2))
    titles = {'single': 'demo/single.png — SWCNT (train/S12)',
              'few': 'demo/few.png — few-walled (train/S7)',
              'multi': 'demo/multi.png — multi-walled (train/S4)'}
    for ax, name in zip(axs, ['single', 'few', 'multi']):
        ax.imshow(imgs[name], cmap='gray')
        ax.set_title(titles[name], fontsize=9)
        ax.axis('off')
        # 20 nm scale bar (0.2 nm/px -> 100 px)
        ax.plot([20, 120], [490, 490], color='k', lw=3)
        ax.text(20, 478, '20 nm', fontsize=8, color='k')
    fig.tight_layout()
    fig.savefig(OUT + 'fig_demo_images.png', dpi=160)
    plt.close(fig)
    print(json.dumps(rows, indent=2))


if __name__ == '__main__':
    main()
