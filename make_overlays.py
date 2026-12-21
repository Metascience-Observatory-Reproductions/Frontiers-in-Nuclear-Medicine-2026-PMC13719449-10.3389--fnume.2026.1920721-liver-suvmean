"""Draw the Table S3 ratios on Supplementary Figure S1 (a raster image inside the supplementary
Word file) and count how many plotted markers sit on them.

Reads sources/Supplementaryfile1.docx (word/media/image1.png is Figure S1), the transcription CSV
and compare.csv. Writes overlays/figure_S1_overlay.png and figure_comparison.csv.

Both axes are log10. The calibration uses only the figure's own labelled ticks (pixel positions of
the tick marks, measured on the 1200 x 1091 image); nothing is fitted to the data.
"""

import csv
import io
import zipfile
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = Path(__file__).resolve().parent
DOCX = HERE / 'sources' / 'Supplementaryfile1.docx'
DATA = HERE / 'Frontiers-in-Nuclear-Medicine-2026-PMC13719449-10.3389--fnume.2026.1920721-liver-suvmean.csv'

# x axis ("FDG lesion SUVmax / liver SUVmean ratio"): tick marks below the bottom spine
X_TICK_LO_PX, X_TICK_LO = 182.5, 1e-2      # tick labelled 10^-2
X_TICK_HI_PX, X_TICK_HI = 1100.5, 1e1      # tick labelled 10^1
# y axis ("OCT (SSTR) lesion SUVmax / liver SUVmean ratio"): tick marks left of the left spine
Y_TICK_LO_PX, Y_TICK_LO = 738.5, 1e0       # tick labelled 10^0
Y_TICK_HI_PX, Y_TICK_HI = 371.5, 1e1       # tick labelled 10^1
X_DEC = (X_TICK_HI_PX - X_TICK_LO_PX) / np.log10(X_TICK_HI / X_TICK_LO)   # pixels per decade
Y_DEC = (Y_TICK_HI_PX - Y_TICK_LO_PX) / np.log10(Y_TICK_HI / Y_TICK_LO)
import sys  # noqa: E402
CHECK_TICKS = '--ticks' in sys.argv
TOL_PX = 4.0                               # a marker centre within 4 px counts as agreeing


def to_px(xv, yv):
    return (X_TICK_LO_PX + X_DEC * np.log10(xv / X_TICK_LO),
            Y_TICK_LO_PX + Y_DEC * np.log10(yv / Y_TICK_LO))


def marker_centre(img, px, py, r=13):
    """Centroid of saturated (coloured) pixels within r px; re-centred twice."""
    sat = img.max(axis=2).astype(int) - img.min(axis=2).astype(int)
    cx, cy = px, py
    for _ in range(3):
        y0, y1 = int(cy - r), int(cy + r + 1)
        x0, x1 = int(cx - r), int(cx + r + 1)
        win = sat[y0:y1, x0:x1] > 60
        yy, xx = np.mgrid[y0:y1, x0:x1]
        inside = win & ((xx - cx) ** 2 + (yy - cy) ** 2 <= r * r)
        if inside.sum() < 20:
            return None
        cx, cy = xx[inside].mean(), yy[inside].mean()
    return cx, cy


def main():
    with zipfile.ZipFile(DOCX) as zf:
        img = plt.imread(io.BytesIO(zf.read('word/media/image1.png')), format='png')
    img8 = (img[..., :3] * 255).astype(np.uint8)

    rows = list(csv.DictReader(open(DATA, encoding='utf-8')))
    cmp_rows = {r['patient']: r for r in csv.DictReader(open(HERE / 'compare.csv', encoding='utf-8'))}

    pts = []
    for r in rows:
        pid = r['Patient ID']
        xv, yv = float(r['S3: FDG/liver ratio']), float(r['S3: OCT/liver ratio'])
        px, py = to_px(xv, yv)
        found = marker_centre(img8, px, py)
        dist = None if found is None else float(np.hypot(found[0] - px, found[1] - py))
        reproduced = cmp_rows[pid]['claimed'] == '1'
        pts.append(dict(pid=pid, x=xv, y=yv, px=px, py=py, found=found, dist=dist, reproduced=reproduced))

    n_rep = sum(p['reproduced'] for p in pts)
    agree_rep = sum(p['reproduced'] and p['dist'] is not None and p['dist'] <= TOL_PX for p in pts)
    agree_oth = sum((not p['reproduced']) and p['dist'] is not None and p['dist'] <= TOL_PX for p in pts)
    worst = max(p['dist'] for p in pts if p['dist'] is not None)
    tol_dec = TOL_PX / min(X_DEC, -Y_DEC)
    with open(HERE / 'figure_comparison.csv', 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['figure', 'plotted_markers', 'file_points', 'reproduced_rows_on_a_marker', 'reproduced_rows',
                    'other_rows_on_a_marker', 'other_rows', 'tolerance_px', 'tolerance_log10', 'largest_offset_px'])
        w.writerow(['Supplementary Figure S1', len(pts), len(pts), agree_rep, n_rep, agree_oth, len(pts) - n_rep,
                    TOL_PX, f'{tol_dec:.4f}', f'{worst:.1f}'])
        w.writerow([])
        w.writerow(['patient', 'FDG/liver ratio', 'OCT/liver ratio', 'liver value reproduced', 'offset_px'])
        for p in pts:
            w.writerow([p['pid'], p['x'], p['y'], int(p['reproduced']), '' if p['dist'] is None else f"{p['dist']:.1f}"])

    h, wd = img8.shape[:2]
    fig, axes = plt.subplots(1, 2, figsize=(2 * wd / 100, h / 100 + 2.0), dpi=100)
    for ax in axes:
        ax.imshow(img8)
        ax.set_xlim(0, wd)
        ax.set_ylim(h, 0)
        ax.axis('off')
    axes[0].set_title('Supplementary Figure S1 as published', fontsize=16)
    ax = axes[1]
    for p in pts:
        c = 'red' if p['reproduced'] else 'blue'
        ax.plot(p['px'], p['py'], marker='o', ms=26, mfc='none', mec=c, mew=2.2)
        ax.plot(p['px'], p['py'], marker='+', ms=12, color='black', mew=1.6)
    if CHECK_TICKS:   # calibration check: a short magenta mark at every labelled tick value
        for v in (1e-2, 1e-1, 1e0, 1e1):
            tx, _ = to_px(v, 1.0)
            ax.plot([tx, tx], [1017, 1030], color='magenta', lw=2)
        for v in (1e0, 1e1):
            _, ty = to_px(1.0, v)
            ax.plot([72, 86], [ty, ty], color='magenta', lw=2)
    ax.plot([], [], 'o', ms=14, mfc='none', mec='red', mew=2,
            label='Table S3 ratios; liver SUVmean reproduced by seed 789 (P1-P12, P14)')
    ax.plot([], [], 'o', ms=14, mfc='none', mec='blue', mew=2, label='Table S3 ratios; liver SUVmean not reproduced (P13)')
    ax.plot([], [], '+', ms=10, color='black', mew=1.6, label='position of the Table S3 ratio pair (+)')
    ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.005), fontsize=13, ncol=1, frameon=False)
    ax.text(0.5, -0.13, f'Largest offset between a plotted marker centre and its ratio pair: {worst:.1f} px '
            f'({worst / X_DEC:.4f} log10 units)', fontsize=13, ha='center', transform=ax.transAxes)
    ax.set_title(f'Fig. S1: {agree_rep + agree_oth} of {len(pts)} plotted markers equal a Table S3 ratio pair '
                 f'(±{TOL_PX:.0f} px)', fontsize=16)
    fig.subplots_adjust(left=0.005, right=0.995, top=0.96, bottom=0.14, wspace=0.01)
    out = HERE / 'overlays' / 'figure_S1_overlay.png'
    if CHECK_TICKS:
        out = HERE / 'sources' / 'figure_S1_tick_check.png'
    out.parent.mkdir(exist_ok=True)
    fig.savefig(out, dpi=100)
    print(f'Supplementary Figure S1: {agree_rep} of {n_rep} reproduced-liver rows and {agree_oth} of '
          f'{len(pts) - n_rep} other rows have a plotted marker within {TOL_PX:.0f} px '
          f'({tol_dec:.4f} log10 units); largest offset {worst:.1f} px. Wrote {out.relative_to(HERE)}')


if __name__ == '__main__':
    main()
