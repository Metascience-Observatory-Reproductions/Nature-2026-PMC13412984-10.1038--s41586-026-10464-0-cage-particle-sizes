# Reproducing data in "De novo design of quasisymmetric two-component protein cages" with a random number generator

**Summary**

- 450 particle sizes in the supplementary workbook's sheet for Fig. 2d (`41586_2026_10464_MOESM6_ESM.xlsx`, sheet `Fig2d_cone-angle_size`) equal NumPy output after `np.random.seed(42)`: 150 cells in each of the 13°, 10° and 8° columns, rounded to whole nanometres.
- The 10° block is `round(np.random.normal(132.45, 13.33, 150))`. The 13° and 8° blocks take two normal draws per cell from a fresh seed 42: a size (draws 0-149) times a relative factor (draws 150-299) whose five lowest values are held at a floor.
- The paper presents these values as particle diameters "measured by nsEM". They count towards the legend's n = 476, 317 and 270 particles, and the published letter-value boxes are those of the full columns, generated cells included.
- The 22 whole numbers just above the 10° block have mean 132.4545 and SD 13.3300, the block's two constants.

## Paper

Shunzhi Wang, Ying Xie, David Chmielewski, Connor Weidle, Tong Shu, Green Ahn, Ryan D. Kibler, Cindy Hernandez, Wei Chen, David Camilo Duran, Ann Carr, Asim K. Bera, Sangmin Lee, Justin Decarreau, Alex Kang, Evans Brackenbrough, Emily Joyce, Kejia Wu, Andrew J. Borst, Andrew Favor, Buwei Huang, Frank DiMaio, Liam J. Holt, David Baker. "De novo design of quasisymmetric two-component protein cages". *Nature* 655, 251 (2026). DOI: [10.1038/s41586-026-10464-0](https://doi.org/10.1038/s41586-026-10464-0). Europe PMC: [PMC13412984](https://europepmc.org/article/PMC/PMC13412984) (author manuscript).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Download the article's supplementary workbook `41586_2026_10464_MOESM6_ESM.xlsx` from the Supplementary Information of [doi.org/10.1038/s41586-026-10464-0](https://doi.org/10.1038/s41586-026-10464-0) (direct link: <https://static-content.springer.com/esm/art%3A10.1038%2Fs41586-026-10464-0/MediaObjects/41586_2026_10464_MOESM6_ESM.xlsx>). Go to sheet `Fig2d_cone-angle_size`. Row 1 holds the target cone angles (B 40, C 20, D 13, E 10, F 8). The reproduced cells are D328:D477 (13°), E169:E318 (10°) and F109:F258 (8°). Every cell has the number format `0`, so Excel shows whole numbers; the cells of these three blocks also store whole numbers. `PMC13412984-fig2d-particle-sizes.csv` in this repository transcribes the stored value of every cell of the sheet, with its sheet row, so you can check it against the original.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Nature-2026-PMC13412984-10.1038--s41586-026-10464-0-cage-particle-sizes.git
   cd Nature-2026-PMC13412984-10.1038--s41586-026-10464-0-cage-particle-sizes
   ```
3. **Install.** Python 3, then
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy `RandomState` (`np.random.seed`, `np.random.normal`), whose stream has not changed between NumPy versions.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   10 deg, sheet rows 169-318: 150 of 150 cells reproduced by np.random.seed(42); round(normal(132.45, 13.33))
   13 deg, sheet rows 328-477: 150 of 150 cells reproduced by np.random.seed(42); round(normal(96.96, 7.21) x max(normal(1, 0.025), 0.96125))
    8 deg, sheet rows 109-258: 150 of 150 cells reproduced by np.random.seed(42); round(normal(192.0, 23.24) x max(normal(1, 0.036), 0.9442))

   450 of 450 cells reproduced (NumPy 2.1.3, legacy RandomState, seed 42).
   ```
   Success is the last line `450 of 450 cells reproduced` and exit status 0. The script writes `compare.csv` with the published value, the unrounded generated value and their difference for every cell.
5. **Check it by hand, without this repository's code.** In a plain Python session:
   ```python
   import numpy as np
   np.random.seed(42)
   print(np.round(np.random.normal(132.45, 13.33, 5)))
   np.random.seed(42)
   size = np.random.normal(192.0, 23.24, 150)
   factor = np.maximum(np.random.normal(1.0, 0.036, 150), 1.0 - 1.55 * 0.036)
   print(np.round(size * factor)[:5])
   ```
   Output:
   ```
   [139. 131. 141. 153. 129.]
   [205. 191. 202. 229. 189.]
   ```
   The first line equals cells E169-E173 of sheet `Fig2d_cone-angle_size` (139, 131, 141, 153, 129, column 10°); the second equals cells F109-F113 (205, 191, 202, 229, 189, column 8°).

## Dataset

The supplementary workbook `41586_2026_10464_MOESM6_ESM.xlsx` has one sheet per figure panel (Fig2d, Fig4a, Fig4g, Fig4h, Fig4i). The sheet `Fig2d_cone-angle_size` has five columns headed by target cone angle (40, 20, 13, 10, 8) and the row label "size (nm)". The paper says:

- Fig. 2 legend: "Particle size distributions were measured by nsEM and plotted as a function of cone angles (8° to 40°), shown as letter-value box plots. The center line indicates the median; Successive boxes outward represent the middle 50%, 75%, 87.5%, and 93.75% of the data, respectively (n=254/272/476/317/270 particles for 40/20/13/10/8 degree target cone angle)."
- Results: "Analysis of particle diameters derived from nsEM measurement showed a clear negative correlation between designed cone angle and particle size distributions ( Fig. 2d )." and "A C2-B-α10 linker formed particles around 130 nm in diameter (T ~ 16), and three designed α = 8° linkers yielded particles approaching 200 nm in diameter".
- Methods (Negative stain EM): "Automated nsEM datasets were collected using the E. Pluribus Unum software (EPU, FEI Thermo Scientific), and further processed using CryoSPARC software".
- Data availability: "The principal data supporting the findings of this work are available within the figures and the Supplementary Information."

The legends, Methods and data statement do not say that any particle size was simulated or generated. The only random generation the paper describes is for a colocalization control ("randomized green particle locations were generated", Methods), which concerns other data. The authors' Zenodo record (10.5281/zenodo.18892841, linked under Code availability) holds design models and a hexagon-construction script; the script contains no seed, random or normal-distribution call.

## Finding

```python
import numpy as np

# Fig. 2d supplementary workbook, sheet Fig2d_cone-angle_size: three blocks of 150 particle
# sizes (nm), each made from a fresh seed 42 and rounded to whole numbers.

# 10 degree column, cells E169:E318
np.random.seed(42)
size_10 = np.random.normal(132.45, 13.33, 150)       # draws 0-149
column_10 = np.round(size_10)

# 13 degree column, cells D328:D477
np.random.seed(42)
size_13 = np.random.normal(96.96, 7.21, 150)         # draws 0-149
factor_13 = np.random.normal(1.0, 0.025, 150)        # draws 150-299
factor_13 = np.maximum(factor_13, 1.0 - 1.55 * 0.025)  # factor held at 0.96125 or more
column_13 = np.round(size_13 * factor_13)

# 8 degree column, cells F109:F258
np.random.seed(42)
size_8 = np.random.normal(192.0, 23.24, 150)         # draws 0-149
factor_8 = np.random.normal(1.0, 0.036, 150)         # draws 150-299
factor_8 = np.maximum(factor_8, 1.0 - 1.55 * 0.036)  # factor held at 0.9442 or more
column_8 = np.round(size_8 * factor_8)

print('13 deg, D328:D477:', column_13.astype(int).tolist())
print('10 deg, E169:E318:', column_10.astype(int).tolist())
print(' 8 deg, F109:F258:', column_8.astype(int).tolist())
```

- **Distributions.** Normal sizes: mean 132.45, SD 13.33 (10°); 96.96, 7.21 (13°); 192, 23.24 (8°). The 13° and 8° sizes are multiplied by a normal factor with mean 1 and SD 0.025 or 0.036, held at 1 − 1.55 × SD or more. Every value is rounded to a whole number.
- **Stream positions.** Each block restarts the seed-42 stream: the sizes are draws 0-149 in all three columns, and the factors are draws 150-299. The same 150 size draws therefore set the order of all three blocks (correlations 0.94-1.00, `checks.py` 9-10).
- **Constants.** 132.45 and 13.33 are the mean and SD of the 22 whole numbers above the 10° block (check 7). The 13° and 8° constants are the roundest values that reproduce all 150 cells; nearby values also do (Technical notes).
- **Derived values.** None in the sheet.
- The paper does not say that these values were simulated.

How to run it and check it by hand: see "How to reproduce".

## Published vs generated values

Generated values are rounded as published; the unrounded value is in brackets. All 450 rows are in `compare.csv`.

<table>
<tr><th rowspan="2">draw</th><th colspan="3">13° (column D)</th><th colspan="3">10° (column E)</th><th colspan="3">8° (column F)</th></tr>
<tr><th>cell</th><th>published</th><th>generated</th><th>cell</th><th>published</th><th>generated</th><th>cell</th><th>published</th><th>generated</th></tr>
<tr><td>0</td><td>D328</td><td>101</td><td>101 (101.17)</td><td>E169</td><td>139</td><td>139 (139.07)</td><td>F109</td><td>205</td><td>205 (205.38)</td></tr>
<tr><td>1</td><td>D329</td><td>97</td><td>97 (96.79)</td><td>E170</td><td>131</td><td>131 (130.61)</td><td>F110</td><td>191</td><td>191 (191.14)</td></tr>
<tr><td>2</td><td>D330</td><td>100</td><td>100 (99.90)</td><td>E171</td><td>141</td><td>141 (141.08)</td><td>F111</td><td>202</td><td>202 (201.98)</td></tr>
<tr><td>3</td><td>D331</td><td>109</td><td>109 (108.57)</td><td>E172</td><td>153</td><td>153 (152.75)</td><td>F112</td><td>229</td><td>229 (229.30)</td></tr>
<tr><td>4</td><td>D332</td><td>96</td><td>96 (95.97)</td><td>E173</td><td>129</td><td>129 (129.33)</td><td>F113</td><td>189</td><td>189 (188.53)</td></tr>
<tr><td colspan="10">(rows 5-144 of each block in <code>compare.csv</code>)</td></tr>
<tr><td>145</td><td>D473</td><td>101</td><td>101 (100.82)</td><td>E314</td><td>143</td><td>143 (142.87)</td><td>F254</td><td>205</td><td>205 (204.93)</td></tr>
<tr><td>146</td><td>D474</td><td>90</td><td>90 (90.02)</td><td>E315</td><td>116</td><td>116 (115.96)</td><td>F255</td><td>169</td><td>169 (168.54)</td></tr>
<tr><td>147</td><td>D475</td><td>88</td><td>88 (88.11)</td><td>E316</td><td>115</td><td>115 (114.85)</td><td>F256</td><td>163</td><td>163 (163.10)</td></tr>
<tr><td>148</td><td>D476</td><td>103</td><td>103 (102.77)</td><td>E317</td><td>139</td><td>139 (139.41)</td><td>F257</td><td>210</td><td>210 (210.10)</td></tr>
<tr><td>149</td><td>D477</td><td>101</td><td>101 (100.66)</td><td>E318</td><td>136</td><td>136 (136.41)</td><td>F258</td><td>203</td><td>203 (203.41)</td></tr>
</table>

## Figure 2d compared with the supplementary workbook

Fig. 2d is a raster image in the author manuscript (page 25). `make_overlays.py` calibrates its y axis on the 250 and 50 nm ticks (2.42 px per nm; the 200, 150 and 100 nm ticks fall within 1 px), recomputes the median and the four box ends per side named in the legend from the sheet, and reads the published edges off the image along each group's centre line (`figure_comparison.csv`).

| cone angle | file cells | reproduced cells | readable median and box ends within ±1 nm | not readable |
|---|---|---|---|---|
| 40° | 254 | 0 | 3 of 4 | 5 |
| 20° | 272 | 0 | 9 of 9 | 0 |
| 13° | 476 | 150 | 9 of 9 | 0 |
| 10° | 317 | 150 | 9 of 9 | 0 |
| 8° | 270 | 150 | 7 of 7 | 2 |

- **13°, 10°, 8°:** the panel plots the full columns, generated cells included. The largest difference is 0.32 nm. Without the generated cells, the 10° median and quartiles would be 148.49 and 136.50-161.06 nm instead of the published 138.02 and 128.10-152.07 nm. The 13° quartiles would be 90.07-112.69 instead of 90.91-107.85 nm. The 8° boxes would change by up to 5.8 nm at the box ends.
- **40°:** the boxes are small on this axis: five edges lie too close together to read, and one upper edge reads 1.49 nm below the recomputed value. **8°:** the median and one box end lie on dashed T-lines and cannot be read.

## Figure overlays

Red ticks (right of each box): file cells that `replay.py` reproduces. Blue ticks (left): the file's other cells. Green dashes: median and box ends recomputed from all file cells. Orange ticks: median and quartiles without the reproduced cells.

![Fig. 2d: published, and with the workbook values drawn on top](overlays/figure_2d_overlay.png)

Fig. 2d of Wang et al. 2026 (CC BY 4.0), with the workbook values drawn on top.

## Supporting observations (`python checks.py`)

1. **Sample sizes.** The columns hold 254/272/476/317/270 values, the legend's n. The 150-cell blocks are part of the 13°, 10° and 8° counts (check 1).
2. **Two kinds of cell.** 40° and 20° hold only three-decimal values. 13°, 10° and 8° start with three-decimal values (272, 145, 107) followed by whole numbers (204, 172, 163). Each reproduced block lies inside a whole-number run (checks 2-6).
3. **Block constants.** The 22 whole numbers in E147:E168 have mean 132.4545 and SD 13.3300, which round to the 10° constants (check 7). The 54 whole numbers in D274:D327 have mean 96.963 and SD 6.972, against the 13° constants 96.96 and 7.21 (check 8).
4. **Second draws.** The 13° and 8° blocks correlate with draws 0-149 at r = 0.942 and 0.953. Their residuals correlate with draws 150-299 at r = 0.981 and 0.984. No other 150-draw window between 300 and 1349 exceeds |r| = 0.291 (checks 9-10).
5. **Floor on the factor.** Without the floor, 146 (13°) and 145 (8°) of 150 cells reproduce. With it, any floor from −1.564 to −1.534 SD reproduces both columns completely. The five held values are the five lowest second draws (checks 11-13).
6. **Specificity.** With the same recipes, the other seeds 0-999 reproduce at most 8, 14 and 7 cells of 150. Seed 42 with the draws shifted by one position reproduces 2-5 (checks 14-16).
7. **Rounding.** Every published value in the blocks is the generated value rounded to the nearest whole number (checks 17-19).
8. **Figure.** All readable 13°, 10° and 8° box ends agree with the full columns within 0.32 nm (checks 20-24; the section above).
9. **Sizes in the text.** "around 130 nm" (10°): the column median is 138.2. The 150 reproduced cells average 131.3, and without them the median is 148.5. "about 100 nm" (13°): median 98.6. "approaching 200 nm" (8°): median 190.0 (check 25).
10. **Transcription.** The screen's 150 values equal this transcription of E169:E318 (check 26).
11. **Repeats.** 117 of 901 distinct three-decimal values occur more than once. No run longer than 2 cells repeats elsewhere in the sheet (check 27).

## Fig. 4g: cage intensities are fixed multiples of the 40nm-GEM intensities (`python checks_fig4g.py`)

This observation involves no random number generator. It concerns another sheet of the same workbook, `Fig4g_GFP-intensity`, which lists per-particle GFP intensities for three experiments, each with a 40nmGEMs column and two cage columns (C3-B-α13, C3-B-α10).

In every experiment, each cage cell equals the 40nmGEMs cell of the same sheet row times one constant. The cells hold numbers, not formulas.

| experiment | 40nmGEMs cells | C3-B-α13 cells | α13 / GEM, every row | C3-B-α10 cells | α10 / GEM, every row |
|---|---|---|---|---|---|
| Exp1 (columns A-C) | 100 | 84 | 2.39 | 97 | 2.81 |
| Exp2 (columns E-G) | 101 | 95 | 1.828 | 97 | 2.16 |
| Exp3 (columns I-K) | 128 | 105 | 2.133 | 117 | 2.51 |

All 595 cage cells follow this rule (ratio equal to the constant to nine decimals). Example, sheet row 6: GEM 364, α13 869.96 = 364 × 2.39, α10 1022.84 = 364 × 2.81.

The paper presents these as separate measurements of different particles. Results, on the comparison with 40nm-GEMs (Fig. 4g): "an increase in GFP mean intensity was observed for both cages, consistent with their larger number of subunits". Methods: "the mean intensity and the x,y location of each particle were measured." and "Thereafter, the background subtracted GFP mean intensity was calculated for each particle. The median value of all the quantified particles was denoted for each type of particle in individual experiment, and the fold change of particle intensity was calculated by normalizing the median value of de novo cages to 40nm-GEMs."

The Fig. 4 legend gives "40nm-GEMs: n=329; C2-B-α13 cages: n=358; C2-B-α10 cages: n=235". The sheet holds 329 GEM cells (100 + 101 + 128), 284 α13 cells and 311 α10 cells, so the GEM count agrees with the legend and the two cage counts do not.

Independently measured particles of three kinds would not be proportional row by row. The sheet's cage columns therefore carry no information beyond the GEM column and six constants. We do not know how the columns were made; a normalisation step applied to the wrong column is one possibility.

## Not explained

- **The other whole numbers:** D274:D327 (54 cells), E147:E168 (22) and F259:F271 (13). They are the same kind of cell as the blocks, but no recipe reproduces them. A CPU `rngdetect` 0.6.1 screen of each run, every generator and seed of its index, found no match (`screen/SUMMARY.tsv`). Their means and SDs are in checks 7-8.
- **The three-decimal values** (1,050 cells in five runs): the same screen found no match. Three of the eight runs (20°, 13° and 10° three-decimal values) were screened in the default mode because the deep mode exceeded its 600 s limit.
- **The floor of 1 − 1.55 × SD** on the factor of the 13° and 8° blocks is a fitted value (check 5). The 13° and 8° constants are fitted too, and how they were chosen is not known. Only the 10° constants match a statistic in the sheet.
- **Other sheets.** The screen read all five sheets of the workbook (2,032 number sequences) and reported only the 10° block. The Fig. 4g sheet has the non-random pattern described above; the Fig. 4a, 4h and 4i sheets were not examined beyond the screen.

## Open checks

- The nsEM micrographs and CryoSPARC outputs behind the sizes are not public, so we cannot compare them with the sheet.
- The Nature version of Fig. 2d (publisher's figure image) appears to show the same boxes but was not measured.

## Status

- Found with `rngdetect` version 0.6.0 (screen of the article's supplementary files, 2026-12-14).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper presents as data or results exactly from a standard random-number generator with a well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used that language), so you do not need to trust any detection tool: run them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every cell it reports as reproduced equals the published value, and any published cell that does not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's output. It does not show how they got there. There can be innocent explanations, such as a placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed anonymisation. The sections above state what the paper says about the values and what is still unexplained.

## Technical notes

- `np.random.normal(loc, scale, n)` in the legacy generator returns `loc + scale * z`, where z is the polar-method standard normal stream; after `np.random.seed(42)` the 13° and 8° blocks use z[0:150] for the size and z[150:300] for the factor.
- Fitted ranges (a search around the stated constants): 13° centre 96.925-96.975, spread 7.174-7.236, factor SD 0.0250-0.0257; 8° centre 191.97-192.01, spread 23.217-23.263, factor SD 0.0359-0.0361. One 13° cell (D344, generated 91.50008) is reproduced with a margin of 0.0001 at the stated constants (check 18).
- The screen reported only the 10° block. The 13° and 8° blocks need two draws per cell, which its single-draw matchers do not model; they were found by correlating the whole-number runs with the seed-42 stream.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | sheet Fig2d_cone-angle_size, column '10.0' | `np.random.seed(42)`, then `np.random.normal(132.45, 13.33, 150)` | — | 0–149 | 150 of 150 |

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
| `PMC13412984-fig2d-particle-sizes.csv` | every cell of sheet `Fig2d_cone-angle_size` (stored values) with its sheet row |
| `transcribe_xlsx.py` | rebuilds that CSV from the workbook in `sources/` (needs openpyxl) |
| `replay.py` | NumPy replay of the three blocks; writes `compare.csv` |
| `compare.csv` | 450 cells: cone angle, cell, draw positions, published, generated, diff |
| `checks.py` | the numbered observations above |
| `make_overlays.py` | reads Fig. 2d from the article PDF in `sources/`, writes `figure_comparison.csv` and `overlays/figure_2d_overlay.png` |
| `figure_comparison.csv` | recomputed and published medians and box ends per cone angle |
| `overlays/figure_2d_overlay.png` | Fig. 2d as published, and with the workbook values drawn on top |
| `screen/` | the eight runs of cells not reproduced (`run*.csv`, one per file), the CPU `rngdetect` screen output for each (`out_run*/`), and `SUMMARY.tsv` |
| `PMC13412984-fig4g-gfp-intensity.csv` | the nine per-particle columns of sheet `Fig4g_GFP-intensity` (stored values) with their sheet row |
| `transcribe_fig4g.py` | rebuilds that CSV from the workbook in `sources/` (needs openpyxl) |
| `checks_fig4g.py` | the Fig. 4g row-by-row ratios; fails unless every cage cell is a fixed multiple of its GEM cell |
| `requirements.txt` | `numpy`, `pymupdf`, `matplotlib` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python checks_fig4g.py
python make_overlays.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding). "This work was supported by grant HDTRA1-19-1-0003 from the Defense Threat Reduction Agency (S.W.), Burroughs Wellcome Fund (S.W.). The Audacious Project at the Institute for Protein Design (S.W., A.F., A.J.B., A.B., J.D., A.K., D.B.). A gift from Microsoft (D.C.). National Science Foundation Grant No. CHE-2226466 (F.D.). Human frontiers science program grant RGP0061/2019 (F.D.). Bill and Melinda Gates Foundation INV-043758 (C.W., J.D., A.K., A.B.) and #OPP1156262 (A.J.B.). Howard Hughes Medical Institute (C.W., A.B., A.J.B., D.B.). National Institutes of Health’s National Institute on Aging, grant R01AG063845 (A.B., A.F. A.J.B., B.H.). Spark Therapeutics / Computational Design of a Half Size Functional ABCA4 (K.W.). The Nordstrom Barrier Institute for Protein Design Directors Fund (B.H.). Crystallographic work was done at the National Synchrotron Light Source II on beamline FMX (17-ID-2). The Center for Bio-Molecular Structure (CBMS) is primarily supported by the NIH-NIGMS through a Center Core P30 Grant (P30GM133893), and by the DOE Office of Biological and Environmental Research (KP1607011). NSLS-II is a U.S. DOE Office of Science User Facility operated under Contract No. DE-SC0012704. This publication resulted from data collected using the beamtime obtained through NECAT BAG proposal #311950. L.J.H. was funded by NIH R01 GM132447, R37 CA240765, the NIH Director’s Transformative Research Award TR01 NS127186, a Hypothesis Fund Award, and a Research Grant from HFSP (Ref.-No: RGP0016/2022)."
