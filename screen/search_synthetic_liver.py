"""Search NumPy legacy seeds 0-20000 for the synthetic-FDG liver SUVmean column of Table S1.

Targets: the synthetic column itself, synthetic minus real, and synthetic / real - 1 (14 values;
also the first 12). Each is fitted as a + b * draw against 14 (or 12) consecutive standard-normal
or uniform draws starting at stream positions 0-26. A match would need every residual within the
printed step (0.001); the script prints the best fits. Output saved in search_synthetic_liver.txt.
"""

import numpy as np

real = np.array([2.405, 2.741, 3.840, 4.466, 3.465, 2.511, 3.439, 2.858, 2.560, 4.309, 4.089, 4.555, 3.200, 3.100])
syn = np.array([2.400, 2.832, 3.720, 4.614, 3.403, 2.488, 3.519, 2.829, 2.563, 4.133, 4.160, 4.556, 3.147, 3.162])
targets = {'synthetic': syn, 'synthetic - real': syn - real, 'synthetic / real - 1': syn / real - 1}


def max_resid(windows, y):
    """Largest residual of the least-squares fit y ~ a + b*x for every row of windows."""
    xm = windows.mean(1, keepdims=True)
    xc = windows - xm
    yc = y - y.mean()
    b = (xc @ yc) / (xc * xc).sum(1)
    a = y.mean() - b * xm[:, 0]
    return np.abs(a[:, None] + b[:, None] * windows - y).max(1)


best = []
for seed in range(20001):
    z = np.random.RandomState(seed).standard_normal(40)
    u = np.random.RandomState(seed).random_sample(40)
    for kind, s in (('normal', z), ('uniform', u)):
        for n in (14, 12):
            win = np.lib.stride_tricks.sliding_window_view(s, n)[:27]
            for name, y in targets.items():
                r = max_resid(win, y[:n])
                k = int(r.argmin())
                best.append((float(r[k]), seed, kind, k, n, name))
best.sort()
print('seeds 0-20000, NumPy legacy normal and uniform, stream positions 0-26, 3 targets x (14, 12 values)')
print(f'{len(best)} best-per-(seed, kind, n, target) fits; the 5 smallest largest-residuals:')
for r, seed, kind, k, n, name in best[:5]:
    print(f'  {r:.4f}  seed {seed} {kind} start {k} n {n} target {name}')
print(f'matches with every residual <= 0.001: {sum(b[0] <= 0.001 for b in best)}')
