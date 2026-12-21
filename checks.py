"""Consistency checks on Supplementary Tables S1-S3 and Table 5 (no generator needed except
where a check compares with the seed-789 draws, which it regenerates with NumPy).

Run: python checks.py
"""

import csv
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
DATA = HERE / 'Frontiers-in-Nuclear-Medicine-2026-PMC13719449-10.3389--fnume.2026.1920721-liver-suvmean.csv'
rows = list(csv.DictReader(open(DATA, encoding='utf-8')))
pids = [r['Patient ID'] for r in rows]


def col(name):
    return np.array([float(r[name]) if r[name] not in ('NA', '') else np.nan for r in rows])


real = col('S1: Real FDG liver SUVmean')
syn = col('S1: Synthetic FDG liver SUVmean')
z = np.random.RandomState(789).standard_normal(40)
kit = 3.37996 + 0.88004 * z[:14]
rnd = 3.38 + 0.88 * z[:14]
claimed = [i for i in range(14) if pids[i] != 'P13']
n_obs = 0


def obs(title):
    global n_obs
    n_obs += 1
    print(f'\n{n_obs}. {title}')


# 1 -------------------------------------------------------------------------------------------
obs('Tables S1 and S3 print the same liver column')
same = sum(r['S1: Real FDG liver SUVmean'] == r['S3: Liver SUVmean'] for r in rows)
print(f'   {same} of 14 rows identical (S1 "Real FDG liver SUVmean" vs S3 "Liver SUVmean").')
kitvals = [r['published'] for r in csv.DictReader(open(HERE / 'rngdetect_replay_kit' / 'published_values.csv', encoding='utf-8'))] \
    if (HERE / 'rngdetect_replay_kit' / 'published_values.csv').exists() else None
if kitvals:
    agree = sum(abs(float(v) - real[i % 12]) < 1e-12 for i, v in enumerate(kitvals))
    print(f'   The screen kit lists {len(kitvals)} values (P1-P12 in both tables); {agree} equal this transcription.')

# 2 -------------------------------------------------------------------------------------------
obs('Round constants: np.random.normal(3.38, 0.88) at seed 789')
hit = [i for i in claimed if f'{rnd[i]:.3f}' == f'{real[i]:.3f}']
miss = [i for i in claimed if i not in hit]
print(f'   {len(hit)} of {len(claimed)} claimed patients reproduced with mean 3.38, sd 0.88.')
for i in miss:
    print(f'   {pids[i]}: published {real[i]:.3f}, 3.38 + 0.88 z = {rnd[i]:.5f} (rounds to {rnd[i]:.3f})')
A, B = [], []
for a in np.round(np.arange(3.3790, 3.3810, 0.00001), 5):
    for b in np.round(np.arange(0.8790, 0.8810, 0.00001), 5):
        if np.all(np.abs(a + b * z[claimed] - real[claimed]) <= 0.0005):
            A.append(a)
            B.append(b)
print(f'   On a 0.00001 grid, {len(A)} (mean, sd) pairs reproduce all 13: mean {min(A):.5f}-{max(A):.5f}, '
      f'sd {min(B):.5f}-{max(B):.5f}. replay.py uses the screen kit\'s pair 3.37996, 0.88004.')

# 3 -------------------------------------------------------------------------------------------
obs('P13 and P14 (draws 12 and 13)')
print(f'   P13: published {real[12]:.3f}; draw 12 gives {kit[12]:.5f}.')
print(f'   P14: published {real[13]:.3f}; draw 13 gives {kit[13]:.5f} ({kit[13]:.3f}). The screen matched P1-P12 only.')

# 4 -------------------------------------------------------------------------------------------
obs('Table S3 ratios: lesion SUVmax / liver SUVmean, printed to three decimals')
octm, fdgm = col('S3: OCT SUVmax'), col('S3: Real FDG SUVmax')
po, pf = col('S3: OCT/liver ratio'), col('S3: FDG/liver ratio')
for label, liver in [('printed liver value', real), ('unrounded draw, 3.37996 + 0.88004 z', kit),
                     ('unrounded draw, 3.38 + 0.88 z', rnd)]:
    bad = []
    good = 0
    for i in claimed:
        for nm, num, pub in (('OCT', octm, po), ('FDG', fdgm, pf)):
            if f'{num[i] / liver[i]:.3f}' == f'{pub[i]:.3f}':
                good += 1
            else:
                bad.append(f'{pids[i]} {nm} {num[i] / liver[i]:.4f} vs {pub[i]:.3f}')
    print(f'   from the {label}: {good} of {2 * len(claimed)} ratios of P1-P12, P14 reproduced; differ: {"; ".join(bad)}')
print('   Liver value each patient\'s two printed ratios allow (interval), printed value, draw:')
for i in range(14):
    lo = max(octm[i] / (po[i] + 0.0005), fdgm[i] / (pf[i] + 0.0005))
    hi = min(octm[i] / (po[i] - 0.0005), fdgm[i] / (pf[i] - 0.0005))
    note = 'empty' if lo > hi else ('printed inside' if lo <= real[i] <= hi else 'printed OUTSIDE')
    dn = 'draw inside' if lo <= kit[i] <= hi else 'draw outside'
    print(f'   {pids[i]:>4}: [{lo:.5f}, {hi:.5f}] {note:16s} printed {real[i]:.3f}  draw {kit[i]:.5f} {dn}')

# 5 -------------------------------------------------------------------------------------------
obs('Quadrant classes of Table S3 and Supplementary Figure S1 from the printed ratios (threshold > 1.0)')
cls = {}
for i in range(14):
    k = ('SSTR+' if po[i] > 1 else 'SSTR-') + '/' + ('FDG+' if pf[i] > 1 else 'FDG-')
    cls[k] = cls.get(k, 0) + 1
    assert k.replace('-', '−') in rows[i]['S3: Concordance class'].replace('Dual-positive (SSTR+/FDG+)', 'SSTR+/FDG+').replace(
        'Both-low (SSTR−/FDG−)', 'SSTR−/FDG−') or k == rows[i]['S3: SSTR status'].replace('−', '-') + '/' + rows[i]['S3: FDG status'].replace('−', '-')
print('   ' + ', '.join(f'{k} n = {v}' for k, v in sorted(cls.items())) + ' (paper: 6 SSTR+/FDG+, 5 SSTR+/FDG-, 3 SSTR-/FDG-).')

# 6 -------------------------------------------------------------------------------------------
obs('Liver statistics of Table 5 / Table S2, recomputed from the 14 printed values')


def agreement(r, s):
    d = s - r
    n = len(d)
    pr = stats.pearsonr(r, s)[0]
    fz = np.arctanh(pr)
    lo, hi = np.tanh(fz - 1.959964 / np.sqrt(n - 3)), np.tanh(fz + 1.959964 / np.sqrt(n - 3))
    rho = stats.spearmanr(r, s)[0]
    ccc = 2 * np.cov(r, s, ddof=0)[0, 1] / (r.var() + s.var() + (r.mean() - s.mean()) ** 2)
    p = stats.ttest_rel(s, r).pvalue
    bias, sdd = d.mean(), d.std(ddof=1)
    return (f'n {n}; real {r.mean():.2f} ± {r.std(ddof=1):.2f}; synthetic {s.mean():.2f} ± {s.std(ddof=1):.2f}; '
            f'r {pr:.4f} ({lo:.4f}-{hi:.4f}); rho {rho:.4f}; CCC {ccc:.4f}; paired t P {p:.4f}; '
            f'bias {bias:.4f}; SD diff {sdd:.4f}; LoA {bias - 1.96 * sdd:.4f} to {bias + 1.96 * sdd:.4f}')


print('   ' + agreement(real, syn))
print('   Table 5: 3.40 ± 0.75; 3.39 ± 0.75; r 0.9933 (0.9782-0.9979); rho 0.9780; CCC 0.9933; P 0.967; '
      'bias -0.001; SD 0.087; LoA -0.172 to 0.170')
for lab, a, b in (('SUVmax', 'S1: Real FDG SUVmax', 'S1: Synthetic FDG SUVmax'),
                  ('SUVmean', 'S1: Real FDG SUVmean', 'S1: Synthetic FDG SUVmean'),
                  ('SUVpeak', 'S1: Real FDG SUVpeak', 'S1: Synthetic FDG SUVpeak')):
    r, s = col(a), col(b)
    m = ~np.isnan(r) & ~np.isnan(s)
    print(f'   lesion {lab}: ' + agreement(r[m], s[m]))
print('   Table 5 lesion: SUVmax bias 0.004, P 0.816; SUVmean bias 0.005, P 0.762; SUVpeak (n 13) bias 0.073, P 0.205')
print('   Table S2 (four decimals), from table_S2.csv:')
for r in csv.DictReader(open(HERE / 'table_S2.csv', encoding='utf-8')):
    print(f"     {r['Parameter']}: paired t P {r['Paired t-test P value']}; bias {r['Bias (synthetic - real)']}; "
          f"SD diff {r['Difference SD']}; LoA {r['95% LoA lower']} to {r['95% LoA upper']}")

# 7 -------------------------------------------------------------------------------------------
obs('Synthetic FDG liver SUVmean minus real, and the seed-789 stream after draw 13')
d = syn - real
print('   differences: ' + ', '.join(f'{pids[i]} {d[i]:+.3f}' for i in range(14)))
best = 1e9
for k in range(14, 27):
    x = z[k:k + 14]
    X = np.c_[np.ones(14), x]
    c = np.linalg.lstsq(X, d, rcond=None)[0]
    best = min(best, np.abs(X @ c - d).max())
print(f'   Best affine fit of the 14 differences to 14 consecutive draws starting at 14-26: '
      f'largest residual {best:.3f} (printed step 0.001), so no match there.')

# 8 -------------------------------------------------------------------------------------------
obs('Trailing zeros in the lesion columns of Table S1, per patient')
lesion = [c for c in rows[0] if c.startswith('S1:') and 'liver' not in c]
for r in rows:
    vals = [r[c] for c in lesion if r[c] != 'NA']
    tz = sum(('.' not in v) or v.endswith('00') for v in vals)
    print(f'   {r["Patient ID"]:>4}: {tz} of {len(vals)} printed as whole numbers or ending in "00"')
