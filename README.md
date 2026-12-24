# Reproducing data in "Cascaded deep learning for synthesis of ¹⁸F-FDG PET from ¹⁸F-octreotide: model parameter optimization and performance evaluation" with a random number generator

**Summary**

- The real ¹⁸F-FDG liver SUVmean of 13 of the 14 test-set patients (P1–P12 and P14) equals NumPy's legacy generator with seed 789: `np.random.normal(3.37996, 0.88004, 14)`, printed to three decimals, one draw per patient in patient order. The same column is printed twice in the supplement (Table S1 "Real FDG liver SUVmean" and Table S3 "Liver SUVmean"), so 26 of 26 claimed cells reproduce.
- P13 is the one exception: draw 12 gives 3.006, the tables print 3.200.
- The paper presents these values as measurements: liver SUVmean "measured using a standard volume of interest (VOI) positioned in the mid-right hepatic lobe". It does not say any values were simulated. The only seed it mentions is "A fixed random seed of 10" for model training.
- The Table S3 lesion-to-liver ratios, plotted in Supplementary Figure S1, fit the unrounded draws better than the printed liver values (23 vs 19 of 26 ratios). For P14, the two printed ratios rule out the printed 3.100 and include draw 13 (3.09964).
- The paper's liver agreement results (Table 5: 3.40 ± 0.75, r = 0.9933, ρ = 0.9780, bias −0.001, LoA −0.172 to 0.170) are recomputed from these 14 values together with the 14 printed synthetic-image values. The paired-t P is the exception: 0.971 recomputed, 0.967 published.

## Paper

Ruxi Chang, Liping Yang, Jungang Gao, Xiang Liu, Bo Wang, Yan Li, Xiaoyi Duan. "Cascaded deep learning for synthesis of ¹⁸F-FDG PET from ¹⁸F-octreotide: model parameter optimization and performance evaluation". *Frontiers in Nuclear Medicine* 6, 1920721 (2026). DOI: [10.3389/fnume.2026.1920721](https://doi.org/10.3389/fnume.2026.1920721). Europe PMC: [PMC13719449](https://europepmc.org/article/PMC/PMC13719449).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Open the article at <https://doi.org/10.3389/fnume.2026.1920721> and download the supplementary file `Supplementaryfile1.docx` (Supplementary Material section of the article page, <https://www.frontiersin.org/articles/10.3389/fnume.2026.1920721/full#supplementary-material>, or the Europe PMC page <https://europepmc.org/article/PMC/PMC13719449>). In it:
   - "Supplementary Table S1. Lesion-level quantitative PET measurements in the test cohort", column `Real FDG liver SUVmean` (11th column), rows P1–P14;
   - "Supplementary Table S3. SSTR/FDG concordance classification in the test cohort", column `Liver SUVmean` (5th column), rows P1–P14.

   `Frontiers-in-Nuclear-Medicine-2026-PMC13719449-10.3389--fnume.2026.1920721-liver-suvmean.csv` in this repository is a transcription of Tables S1 and S3 (columns prefixed `S1:` and `S3:`), and `table_S2.csv` of Table S2, so you can check them against the original.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Frontiers-in-Nuclear-Medicine-2026-PMC13719449-10.3389--fnume.2026.1920721-liver-suvmean.git
   cd Frontiers-in-Nuclear-Medicine-2026-PMC13719449-10.3389--fnume.2026.1920721-liver-suvmean
   ```
3. **Install.** Python 3, then:
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy `RandomState` (`np.random.seed`), whose stream has not changed between NumPy versions.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   S1: Real FDG liver SUVmean: P1-P12 and P14 compared with np.random.normal(3.37996, 0.88004, 14), seed 789
   S3: Liver SUVmean: P1-P12 and P14 compared with np.random.normal(3.37996, 0.88004, 14), seed 789
   P13 (draw 12, not claimed): published 3.200, generated 3.006

   26 of 26 claimed cells reproduced at the printed precision (two tables x 13 patients).
   ```
   Success is the last line `26 of 26 ...` and exit status 0. It writes `compare.csv` with the published value, the exact generated value and their difference for every patient in both tables.
5. **Check it by hand, without this repository's code.** In a plain Python session with NumPy:
   ```python
   import numpy as np
   np.random.seed(789)
   liver = np.random.normal(3.37996, 0.88004, 14)
   print([f'{v:.3f}' for v in liver[:5]])
   ```
   It prints `['2.405', '2.741', '3.840', '4.466', '3.465']`. These are the published liver SUVmean values of P1 (2.405), P2 (2.741), P3 (3.840), P4 (4.466) and P5 (3.465) in Table S1, column `Real FDG liver SUVmean`, and in Table S3, column `Liver SUVmean`.

## Dataset

Supplementary Table S1 lists, for the 14 test-set patients, lesion SUVmax, SUVmean and SUVpeak on ¹⁸F-octreotide (OCT), real ¹⁸F-FDG and synthetic ¹⁸F-FDG images, and the liver SUVmean on real and synthetic FDG images. Table S3 repeats the real-FDG liver SUVmean as "Liver SUVmean" and divides the lesion SUVmax values by it. What the paper says:

- Methods (Image quality assessment): "The mean standardized uptake value (SUVmean) was measured using a standard volume of interest (VOI) positioned in the mid-right hepatic lobe (3-cm spherical VOI excluding major blood vessels)." and "In the 14 patients of the test set, lesion size (long and short diameters), SUVmax, SUVmean, and SUVpeak were measured on both real 18 F-FDG and synthetic 18 F-FDG images".
- Table S1 title and note (supplementary file): "Supplementary Table S1. Lesion-level quantitative PET measurements in the test cohort"; "(4) Liver SUVmean was measured using ROIs placed at the same anatomical level on the real and synthetic FDG images."
- Table S3 note (supplementary file): "(2) Because OCT liver SUVmean data were unavailable, real FDG liver SUVmean was used as the common reference for both tracers; this represents a methodological limitation."
- Results (Lesion-level and liver quantitative consistency analysis of SUV): "For liver background quantification, synthetic and real images showed SUVmean values of 3.39 ± 0.75 and 3.40 ± 0.75, respectively (r = 0.9933, P < 0.001; ρ = 0.9780), with no significant difference on the paired t-test (bias = −0.001; P = 0.967; 95% LoA: −0.172 to 0.170)."
- Table 5 footnote: "Liver background quantification (SUVmean) was highly consistent between real and synthetic images, further confirming reference-organ fidelity."
- Model training and implementation: "A fixed random seed of 10 was used." (model training; a different seed).
- Data availability statement: "The raw data supporting the conclusions of this article will be made available by the authors, without undue reservation."

No sentence in the Methods, the table notes, the captions or the data statement says that any liver value was simulated or generated.

## Finding

```python
import numpy as np

np.random.seed(789)

# Real FDG liver SUVmean, one draw per test-set patient, P1 to P14 in order
# (Supplementary Table S1 "Real FDG liver SUVmean" and Table S3 "Liver SUVmean")
liver = np.random.normal(3.37996, 0.88004, 14)

for k in range(14):
    print(f'P{k + 1}', f'{liver[k]:.3f}')
```

- **Distribution.** Normal, mean 3.37996, SD 0.88004, printed to three decimals. The fit allows mean 3.37992–3.38001 and SD 0.87999–0.88009 (checks.py, observation 2). The round pair 3.38 and 0.88 reproduces 12 of the 13 values. P8 is the exception: 2.85852 prints as 2.859, the table has 2.858.
- **Stream positions.** Draws 0–13 in patient order. The screen matched P1–P12 (draws 0–11). P14 (draw 13, 3.09964) prints as 3.100, as published. P13 (draw 12, 3.00583) does not: the tables print 3.200.
- **Derived columns.** Table S3's `OCT/liver ratio` and `FDG/liver ratio` divide the lesion SUVmax by the liver value. They reproduce better with the unrounded draws (23 of 26) than with the printed liver values (19 of 26). P13's ratios fit 3.200.
- **No disclosure.** The paper does not say that these values were simulated.
- The other columns of Table S1, including the synthetic-FDG liver SUVmean, are not reproduced (see "Not explained").

To run and check it, see "How to reproduce".

## Published vs generated values

Generated values are rounded to three decimals as printed; `*` marks the cell that does not reproduce. Exact values and differences: `compare.csv`.

<table>
<tr><th rowspan="2">Patient</th><th rowspan="2">draw</th><th colspan="2">Table S1: Real FDG liver SUVmean</th><th colspan="2">Table S3: Liver SUVmean</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>P1</td><td>0</td><td>2.405</td><td>2.405</td><td>2.405</td><td>2.405</td></tr>
<tr><td>P2</td><td>1</td><td>2.741</td><td>2.741</td><td>2.741</td><td>2.741</td></tr>
<tr><td>P3</td><td>2</td><td>3.840</td><td>3.840</td><td>3.840</td><td>3.840</td></tr>
<tr><td>P4</td><td>3</td><td>4.466</td><td>4.466</td><td>4.466</td><td>4.466</td></tr>
<tr><td>P5</td><td>4</td><td>3.465</td><td>3.465</td><td>3.465</td><td>3.465</td></tr>
<tr><td>P6</td><td>5</td><td>2.511</td><td>2.511</td><td>2.511</td><td>2.511</td></tr>
<tr><td>P7</td><td>6</td><td>3.439</td><td>3.439</td><td>3.439</td><td>3.439</td></tr>
<tr><td>P8</td><td>7</td><td>2.858</td><td>2.858</td><td>2.858</td><td>2.858</td></tr>
<tr><td>P9</td><td>8</td><td>2.560</td><td>2.560</td><td>2.560</td><td>2.560</td></tr>
<tr><td>P10</td><td>9</td><td>4.309</td><td>4.309</td><td>4.309</td><td>4.309</td></tr>
<tr><td>P11</td><td>10</td><td>4.089</td><td>4.089</td><td>4.089</td><td>4.089</td></tr>
<tr><td>P12</td><td>11</td><td>4.555</td><td>4.555</td><td>4.555</td><td>4.555</td></tr>
<tr><td>P13</td><td>12</td><td>3.200</td><td>3.006*</td><td>3.200</td><td>3.006*</td></tr>
<tr><td>P14</td><td>13</td><td>3.100</td><td>3.100</td><td>3.100</td><td>3.100</td></tr>
</table>

## Figure S1 compared with Table S3

Supplementary Figure S1 ("Four-quadrant distribution of SSTR and FDG uptake in the test cohort") plots, on log axes, each patient's FDG lesion SUVmax / liver SUVmean ratio (x) against the OCT lesion SUVmax / liver SUVmean ratio (y). The ratios are Table S3's, which divide by the liver values above. The figure is a raster image in the supplementary Word file. `make_overlays.py` calibrates both axes from the labelled tick marks (10⁻² and 10¹ on x, 10⁰ and 10¹ on y), places each Table S3 ratio pair on it, and measures the centre of the plotted marker near it (`figure_comparison.csv`).

| panel | plotted markers | Table S3 rows | rows on a marker (reproduced liver / other) | tolerance | largest offset |
|---|---|---|---|---|---|
| Fig. S1 | 14 | 14 | 13 of 13 / 1 of 1 | 4 px (0.013 log10 units) | 2.5 px (P7) |

- Fig. S1 plots Table S3's ratios: every marker is within 2.5 px of its ratio pair, the other 13 within 1.0 px. At this resolution one pixel is about 0.0033 log10 units (0.8% of the ratio), so the figure cannot separate a ratio computed from the printed liver value from one computed from the unrounded draw.
- The quadrant counts in the figure legend (6, 5, 3 and 0) follow from the printed ratios and the 1.0 threshold (checks.py, observation 5).

## Figure overlays

Left: the figure as published. Right: red ring and black `+` at each Table S3 ratio pair whose liver value `replay.py` reproduces (P1–P12, P14); blue ring for P13, whose liver value does not reproduce.

![Fig. S1: published, and with the Table S3 values drawn on top](overlays/figure_S1_overlay.png)

Supplementary Figure S1 of Chang et al. 2026 (CC BY 4.0), with the Table S3 values drawn on top.

## Supporting observations (`python checks.py`)

1. **Two copies.** Table S1 "Real FDG liver SUVmean" and Table S3 "Liver SUVmean" are identical in 14 of 14 rows. The screen's replay kit lists 24 values (P1–P12 in both tables); all 24 equal this transcription.
2. **Constants.** On a 0.00001 grid, 60 (mean, SD) pairs reproduce all 13 values: mean 3.37992–3.38001, SD 0.87999–0.88009. With 3.38 and 0.88, 12 of 13 reproduce (P8: 2.85852 rounds to 2.859, published 2.858).
3. **P13 and P14.** Draw 12 gives 3.00583 (P13 prints 3.200). Draw 13 gives 3.09964, which prints as P14's 3.100.
4. **Ratios in Table S3.** From the printed liver values, 19 of the 26 ratios of P1–P12 and P14 reproduce (P2, P6 and P8 both ratios differ, and P14's OCT ratio: 1.6774 vs 1.678). From the unrounded draws, 23 of 26 reproduce, with either constant pair. For each patient, the liver value the two printed ratios allow is an interval. The printed value lies outside it for P2, P6 and P14, and the draw lies inside it for P6 and P14. P8's two ratios allow no common value. P13's interval, 3.20000–3.20237, contains the printed 3.200 and not draw 12.
5. **Quadrant classes.** The printed ratios with the 1.0 threshold give SSTR+/FDG+ n = 6, SSTR+/FDG− n = 5, SSTR−/FDG− n = 3, as in Table S3, Figure S1 and the Results.
6. **Table 5 liver statistics** from the 14 printed real and 14 printed synthetic values: real 3.40 ± 0.75, synthetic 3.39 ± 0.75, r 0.9933 (95% CI 0.9782–0.9979), ρ 0.9780, Lin's CCC 0.9933, bias −0.0009, SD of differences 0.0872, LoA −0.1718 to 0.1701. At Table 5's printed precision these equal the published values except the paired-t P: 0.9712 recomputed, 0.967 published. Table S2 prints four decimals: SD 0.0871, LoA −0.1717 to 0.1698, P 0.9669, each a little off the recomputed values. For the lesion columns, the means, SDs, r, ρ and CCC equal Table 5. The paired-t P values are 0.8102, 0.7660 and 0.2056 (published 0.816, 0.762, 0.205). Table S2's SUVmean and SUVpeak bias and LoA differ by 1–2 units in the fourth decimal.
7. **Synthetic-minus-real differences.** The synthetic liver values differ from the real ones by −0.176 to +0.148. No fit to seed 789's draws 14–39 comes within the printed step (smallest largest residual 0.141).
8. **Rounded rows.** In the nine lesion columns of Table S1, rows P11–P14 have 4–6 values that are whole numbers or end in "00". Rows P1–P10 have 0–3.

## Not explained

- **P13's liver value** (3.200 in both tables; draw 12 gives 3.006). Its Table S3 ratios are consistent with 3.200.
- **The synthetic FDG liver SUVmean column** (Table S1, 12th column). It is not reproduced as a generator column, as synthetic minus real, or as synthetic / real. Evidence:
  - a NumPy legacy search over seeds 0–20,000 (normal and uniform, stream positions 0–26, 240,012 best fits, none within 0.001): `screen/search_synthetic_liver.py`, `screen/search_synthetic_liver.txt`;
  - a CPU `rngdetect` 0.6.1 `--deep` screen (34,246 streams from 1,105 seeds) of the synthetic column and of synthetic minus real found nothing; the same screen of the real liver column, as a positive control, finds seed 789 (`screen/*.screen.json`).
- **Constants.** Why the fit needs five-decimal constants (3.37996, 0.88004) and the round pair 3.38 and 0.88 misses P8 by one unit in the last digit.
- **Ratio mismatches.** P2's OCT ratio and both of P8's ratios differ from every candidate liver value by one unit in the last digit (checks.py, observation 4).
- **Small differences** between the recomputed and published paired-t P values, and Table S2's fourth decimals (observation 6).
- **The other columns** of Tables S1–S3 (lesion SUV values) were in the screened supplementary file; the screen reported no match in them.

## Open checks

- Whether the authors' raw PET measurements (the data statement says they "will be made available by the authors") agree with this column.
- Figure 5 (lesion-level scatter and Bland–Altman plots) does not plot the liver values and was not compared.
- No earlier version (preprint or thesis) was found in Europe PMC.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-21).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match. It does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | Supplementaryfile1.docx [table 1], column | `np.random.seed(789)`, then `np.random.normal(3.37996, 0.88004, 12)` | — | 0–11 | 12 of 12 |
| F2B1 | Supplementaryfile1.docx [table 3], column | `np.random.seed(789)`, then `np.random.normal(3.37996, 0.88004, 12)` | — | 0–11 | 12 of 12 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `Frontiers-in-Nuclear-Medicine-2026-PMC13719449-10.3389--fnume.2026.1920721-liver-suvmean.csv` | Supplementary Tables S1 and S3, transcribed (columns prefixed `S1:` and `S3:`) |
| `table_S2.csv` | Supplementary Table S2, transcribed |
| `replay.py` | regenerates the liver column with NumPy and compares both tables; writes `compare.csv` |
| `compare.csv` | published, generated and diff for every patient in Tables S1 and S3 |
| `checks.py` | constants, P13/P14, Table S3 ratios, quadrant classes, Table 5 statistics, synthetic column, rounded rows |
| `make_overlays.py` | draws the Table S3 ratios on Supplementary Figure S1; writes `overlays/figure_S1_overlay.png` and `figure_comparison.csv` |
| `figure_comparison.csv` | marker-by-marker comparison of Figure S1 with Table S3 |
| `overlays/figure_S1_overlay.png` | Figure S1 as published and with the Table S3 values drawn on top |
| `screen/` | search of the synthetic liver column (script and output) and the CPU `rngdetect` screen output |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python make_overlays.py   # needs sources/Supplementaryfile1.docx (the supplementary file, downloaded)
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "The author(s) declared that financial support was received for this work and/or its publication. This study was supported by the Innovation Fund of the National High-Performance Medical Device Innovation Center (NMED2024CX-01-004)."
