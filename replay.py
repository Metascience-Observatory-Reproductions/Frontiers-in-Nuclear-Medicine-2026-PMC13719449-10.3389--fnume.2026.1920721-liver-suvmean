"""Regenerate the real-FDG liver SUVmean values of Supplementary Tables S1 and S3.

NumPy legacy RandomState, seed 789: np.random.normal(3.37996, 0.88004, 14), printed to three
decimals. Draw k belongs to patient P(k+1). Every patient except P13 (draw 12) is claimed.
The same 14 values appear twice in the supplement: Table S1 "Real FDG liver SUVmean" and
Table S3 "Liver SUVmean"; both are compared here.

Writes compare.csv (published, generated, diff) and exits non-zero on any mismatch.
"""

import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / 'Frontiers-in-Nuclear-Medicine-2026-PMC13719449-10.3389--fnume.2026.1920721-liver-suvmean.csv'

MEAN, SD, SEED, N = 3.37996, 0.88004, 789, 14
NOT_CLAIMED = {'P13'}          # draw 12 gives 3.006; the tables print 3.200
COLUMNS = ['S1: Real FDG liver SUVmean', 'S3: Liver SUVmean']

np.random.seed(SEED)
generated = np.random.normal(MEAN, SD, N)

rows = list(csv.DictReader(open(DATA, encoding='utf-8')))
out, ok, n, fails = [], 0, 0, []
for k, r in enumerate(rows):
    pid = r['Patient ID']
    g = float(generated[k])
    rec = {'patient': pid, 'draw': k, 'claimed': int(pid not in NOT_CLAIMED)}
    for col in COLUMNS:
        tag = col.split(':')[0]
        text = r[col]
        pub = float(text)
        d = pub - g
        rec[f'{tag}_published'] = text
        rec[f'{tag}_generated'] = repr(g)
        rec[f'{tag}_diff'] = '0' if d == 0 else f'{d:.2e}'
        if pid in NOT_CLAIMED:
            continue
        n += 1
        if f'{g:.3f}' == f'{pub:.3f}':       # printed to three decimals
            ok += 1
        else:
            fails.append((pid, col, text, g))
    out.append(rec)

with open(HERE / 'compare.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

for col in COLUMNS:
    print(f'{col}: P1-P12 and P14 compared with np.random.normal({MEAN}, {SD}, {N}), seed {SEED}')
p13 = next(o for o in out if o['patient'] == 'P13')
print(f"P13 (draw 12, not claimed): published {p13['S1_published']}, generated {float(p13['S1_generated']):.3f}")
for pid, col, text, g in fails:
    print(f'MISMATCH {pid} {col}: published {text}, generated {g:.3f}')
print(f'\n{ok} of {n} claimed cells reproduced at the printed precision (two tables x 13 patients).')
sys.exit(0 if ok == n else 1)
