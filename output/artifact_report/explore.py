import sys, time, json
import numpy as np
sys.path.insert(0, '/Users/dineshkrishnakumar/Documents/Default Project/autonomous-tem-cnt-3.6-main/solution')
import temtwin
from measure import measure

DATA = '/Users/dineshkrishnakumar/repositories/cab-ucf/tem_cnt_data/eval/'
OUT = '/Users/dineshkrishnakumar/Documents/Default Project/autonomous-tem-cnt-3.6-main/output/artifact_report/'

def open_eval(name, n=384):
    txt = open(DATA + name + '.toml').read()
    return temtwin.open('eval-' + name, samples=[txt], n=n)

def find_tube(truth, dmin, dmax, box=20e-6, step=4e-6):
    """Return list of tube segments in [dmin,dmax] nm; dedupe by midpoint proximity."""
    res = []
    for x in np.arange(-box, box + 1e-12, step):
        for y in np.arange(-box, box + 1e-12, step):
            for t in truth.tubes(x - 2e-6, y - 2e-6, x + 2e-6, y + 2e-6):
                d = t['outer'] * 1e9
                if dmin <= d <= dmax and t['length'] > 30e-9:
                    a = np.array(t['a'][:2]); b = np.array(t['b'][:2]); mid = (a + b) / 2
                    res.append((mid, t))
    # dedupe
    uniq = []
    for mid, t in res:
        if not any(np.linalg.norm(mid - m) < 5e-9 for m, _ in uniq):
            uniq.append((mid, t))
    return uniq

if __name__ == '__main__':
    name = sys.argv[1] if len(sys.argv) > 1 else 'S1'
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 384
    scope, truth = open_eval(name, n)
    cands = find_tube(truth, 0.8, 15.0)
    print(name, 'candidates', len(cands), [round(t['outer']*1e9, 2) for _, t in cands[:10]])
    # pick the thickest and thinnest
    cands.sort(key=lambda z: z[1]['outer'])
    for label, idx in [('thin', 0), ('thick', -1)]:
        mid, t = cands[idx]
        scope.move_to(float(mid[0]), float(mid[1]), dt=0.1)
        scope.set({'mag': 100000, 'obj.focus': -42e-9, 'c2': 21.0, 'ht': 80000, 'beam.blank': 0, 'mode': 0, 'stem': 0, 'cold_trap': 1.0})
        t0 = time.time(); f = scope.acquire(4.0); dt = time.time() - t0
        px = f.dx * 1e9
        tubes = measure(f.data, px)
        print(label, 'true outer', round(t['outer']*1e9, 2), 'walls', len(t['walls']), 'acq', round(dt, 1), 's',
              'shape', f.data.shape, 'mean', round(float(f.data.mean()), 1), 'std', round(float(f.data.std()), 1))
        print('   measured', [(round(m.diameter_nm, 2), round(m.confidence, 2), round(m.visible_length_nm, 1)) for m in tubes])
        np.save(OUT + f'explore_{name}_{label}.npy', f.data)
        with open(OUT + f'explore_{name}_{label}.json', 'w') as fh:
            json.dump({'true_outer_nm': t['outer']*1e9, 'walls': len(t['walls']), 'px_nm': px,
                       'a': (np.array(t['a'])*1e9).tolist(), 'b': (np.array(t['b'])*1e9).tolist()}, fh)
