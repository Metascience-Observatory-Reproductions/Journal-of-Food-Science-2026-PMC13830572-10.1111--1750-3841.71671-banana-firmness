# Reproducing data in "Electrical Impedance Spectroscopy for Monitoring Dielectric Relaxation and Ripening‐Associated Changes in Banana Tissue" with a random number generator

**Summary**

- All 20 values of the "Firmness Day 1 (N)" column of Table S1 (Supporting Information, bananas B01–B20) equal the first 20 draws of NumPy's `np.random.default_rng(42)`, as `48.5 + 3.8 × standard_normal`, rounded to 0.1 N.
- The paper presents them as texture-analyser measurements: "The individual firmness and SSC measurements obtained for the 20 banana samples are provided in Table S1." No sentence in the article or the Supporting Information says that any value was simulated.
- The Day-1 summary in the Results, "48.39 ± 3.31 N", and the Day-1 bar of Figure 11 are the mean ± SD of these 20 generated values.
- The other seven columns (firmness on Days 3, 5, 7; SSC on Days 1–7) are not reproduced, but six of them, or their ratios to or changes from the previous day, correlate with the next draws of the same stream in column order (r = +0.56 to +1.00; SSC Day 3 does not, observation 3): Day 3 / Day 1 correlates +0.98 with draws 20–39, and SSC Day 7 − SSC Day 5 is within rounding of 2.7 + 0.55 × draws 140–159 for all 20 bananas.

## Paper

Mohamed Ben Bechir and Faisal Alresheedi. "Electrical Impedance Spectroscopy for Monitoring Dielectric Relaxation and Ripening‐Associated Changes in Banana Tissue". *Journal of Food Science* 91(12), e71671 (2026). DOI: [10.1111/1750-3841.71671](https://doi.org/10.1111/1750-3841.71671). Europe PMC: [PMC13830572](https://europepmc.org/article/PMC/PMC13830572).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Open the article at <https://doi.org/10.1111/1750-3841.71671> (or <https://pmc.ncbi.nlm.nih.gov/articles/PMC13830572/>) and download its Supporting Information, `jfds71671-sup-0001-SuppMat.pdf` (in PMC: `JFDS-91-0-s001.pdf`). On page 3, under "Supplementary Tables", the table lists bananas B01–B20 with Firmness and SSC on Days 1, 3, 5 and 7 and Mean and SD rows; this README calls it Table S1, as the article does. The reproduced cells are the 20 rows B01–B20 of the first data column, "Firmness Day 1 (N)". `table_S1_firmness_ssc.csv` in this repository is a transcription of the whole table, including the Mean and SD rows, so it can be checked against the PDF.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Journal-of-Food-Science-2026-PMC13830572-10.1111--1750-3841.71671-banana-firmness.git
   cd Journal-of-Food-Science-2026-PMC13830572-10.1111--1750-3841.71671-banana-firmness
   ```
3. **Install.** Python 3, then:
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's `Generator` with its default bit generator PCG64 (`np.random.default_rng`), whose stream for a given seed is fixed by NumPy's stream-compatibility policy. `replay.py` needs only NumPy; SciPy, PyMuPDF and matplotlib are for `make_overlays.py`.
4. **Run the replay.**
   ```
   python replay.py
   ```
   Output:
   ```
   Table S1, Firmness Day 1 (N), bananas B01-B20
   generator: np.random.default_rng(42).standard_normal(20), draws 0-19; value = 48.5 + 3.8 * z
   largest |published - generated| = 0.0491 N (printed step 0.1 N)
   20 of 20 Firmness Day 1 values reproduced at the printed precision.
   ```
   Success is the last line `20 of 20 ...` and exit status 0. The script writes `compare.csv` with the published value, the exact generated value and their difference for every cell.
5. **Check it by hand, without this repository's code.** In a plain Python session:
   ```python
   import numpy as np
   rng = np.random.default_rng(42)
   z = rng.standard_normal(5)
   print(np.round(48.5 + 3.8 * z, 1))
   ```
   prints `[49.7 44.5 51.4 52.1 41.1]`, which are Table S1's Firmness Day 1 values for B01 (49.7), B02 (44.5), B03 (51.4), B04 (52.1) and B05 (41.1).

## Table S1

Table S1 has one row per banana (B01–B20), firmness in N and SSC in °Brix on Days 1, 3, 5 and 7, then Mean and SD rows. What the paper says about these values:

- Materials and Sample Preparation: "Twenty independent banana fruits were used as biological replicates and stored under identical ambient laboratory conditions throughout a 7‐day ripening period."
- Firmness and SSC Measurements: "Firmness was measured in the equatorial region of the fruit using a TA.XTplusC Texture Analyser"; "two measurements were performed on opposite sides of each analyzed fruit under identical measurement conditions, and the mean value was used as the representative firmness."
- Results and Discussion: "Mean firmness decreased progressively from 48.39 ± 3.31 N at Day 1 to 34.95 ± 2.95 N at Day 3, 21.57 ± 1.74 N at Day 5, and 11.55 ± 1.05 N at Day 7." and "The individual firmness and SSC measurements obtained for the 20 banana samples are provided in Table S1."
- Figure 11 caption: "Values are presented as mean ± SD for 20 biological replicates." Figure 12 caption: "The plots include paired individual measurements obtained from 20 banana samples across four ripening stages (Days 1, 3, 5, and 7)."

The article has no data availability statement. A search of the article XML and the Supporting Information for "simulat", "random", "synthetic", "seed", "hypothetic", "illustrat" and "example" finds no sentence about generated, simulated or example values.

## Finding

```python
import numpy as np

# NumPy Generator (PCG64), seed 42
rng = np.random.default_rng(42)

# Table S1, "Firmness Day 1 (N)", bananas B01 to B20: draws 0-19
firmness_day1 = 48.5 + 3.8 * rng.standard_normal(20)

# printed with one decimal
firmness_day1 = np.round(firmness_day1, 1)
print(firmness_day1)
```

- Distribution: normal with mean 48.5 N and SD 3.8 N (`rng.normal(48.5, 3.8, 20)` gives the identical numbers), rounded to 0.1 N.
- Stream positions: draws 0–19 of seed 42, in table order (draw 0 is B01, draw 19 is B20).
- Derived values: the Mean and SD rows of Table S1 and the Results text ("48.39 ± 3.31 N") are the mean and SD of the 20 rounded values; the unrounded generated values give 48.37 ± 3.31.
- The paper does not say that the values were simulated.

Running and checking it: see "How to reproduce".

## Published vs generated values

Built from `compare.csv`.

| Banana | draw | Firmness Day 1 (N), published | generated, rounded to 0.1 | generated (exact) |
|---|---|---|---|---|
| B01 | 0 | 49.7 | 49.7 | 49.6579 |
| B02 | 1 | 44.5 | 44.5 | 44.5481 |
| B03 | 2 | 51.4 | 51.4 | 51.3517 |
| B04 | 3 | 52.1 | 52.1 | 52.0741 |
| B05 | 4 | 41.1 | 41.1 | 41.0861 |
| B06 | 5 | 43.6 | 43.6 | 43.5517 |
| B07 | 6 | 49.0 | 49.0 | 48.9858 |
| B08 | 7 | 47.3 | 47.3 | 47.2983 |
| B09 | 8 | 48.4 | 48.4 | 48.4362 |
| B10 | 9 | 45.3 | 45.3 | 45.2584 |
| B11 | 10 | 51.8 | 51.8 | 51.8417 |
| B12 | 11 | 51.5 | 51.5 | 51.4556 |
| B13 | 12 | 48.8 | 48.8 | 48.7509 |
| B14 | 13 | 52.8 | 52.8 | 52.7835 |
| B15 | 14 | 50.3 | 50.3 | 50.2765 |
| B16 | 15 | 45.2 | 45.2 | 45.2347 |
| B17 | 16 | 49.9 | 49.9 | 49.9013 |
| B18 | 17 | 44.9 | 44.9 | 44.8562 |
| B19 | 18 | 51.8 | 51.8 | 51.8381 |
| B20 | 19 | 48.3 | 48.3 | 48.3103 |

## Figure 11 and Figure 12a compared with Table S1

Figure 11 plots the mean ± SD of every Table S1 column. Figure 12a plots, for each banana and day, the dispersion index (DI) against firmness; DI is not in Table S1, so only the firmness (x) positions can be compared. Both figures are raster images; the axes are calibrated from their own labelled tick marks (`make_overlays.py`).

| figure | series | compared | agree | tolerance |
|---|---|---|---|---|
| Fig. 11 | 4 firmness columns | error-bar ends (mean ± SD) | 8 of 8 | ±0.15 N |
| Fig. 11 | 4 SSC columns | error-bar ends (mean ± SD) | 8 of 8 | ±0.06 °Brix |
| Fig. 12a | Firmness Day 1 (reproduced) | Table S1 values with a dot at their x | 14 of 20 | ±0.2 N |
| Fig. 12a | Firmness Day 3, 5, 7 | Table S1 values with a dot at their x | 41 of 60 | ±0.2 N |

- **Figure 11** plots the Table S1 means and SDs: all 16 error-bar ends lie within 2 image pixels of the values recomputed from the table. The Day-1 firmness bar (45.06–51.69 N read off the image; 45.08–51.69 N from the table) is the mean ± SD of the generated values.
- **Figure 12a** does not plot exactly the Table S1 firmness values. 55 of the 80 Table S1 values have a plotted dot within ±0.2 N of their firmness. For Day 1, two green dots sit at about 45.9 and 46.2 N, where Table S1 has no Day-1 value (its nearest are 45.3 and 47.3 N), and no dot is plotted at 52.8 N (B14), the largest Day-1 value. Some of the other unmatched values lie in clusters of overlapping dots, where the dot centres found by the script are less certain (Day 7 especially); the per-day lists are in `figure_comparison.csv`.

## Figure overlays

Figure 11, right panel: the Table S1 mean (open circle) ± SD (caps) drawn beside each published bar, red for the reproduced Firmness Day 1 column and blue for the other columns, with dotted lines at the level of each end. Figure 12a, right panel: a vertical line at each Table S1 firmness value through that day's dots (red Day 1, blue Days 3–7; dashed if no dot lies within ±0.2 N), and a grey ring around each plotted dot with no Table S1 value within ±0.2 N.

![Fig. 11: published, and with the Table S1 values drawn on top](overlays/figure_11_overlay.png)

Fig. 11 of Ben Bechir et al. 2026 (CC BY 4.0), with the Table S1 values drawn on top.

![Fig. 12a: published, and with the Table S1 values drawn on top](overlays/figure_12a_overlay.png)

Fig. 12a of Ben Bechir et al. 2026 (CC BY 4.0), with the Table S1 values drawn on top.

## Supporting observations

`python checks.py` prints these, with the numbers:

1. The mean and SD of all eight Table S1 columns, recomputed from the 20 printed rows, equal the table's Mean and SD rows and the Results text. Two exact means end in a 5 (48.385 and 18.355) and are printed rounded up (48.39, 18.36).
2. The Day-1 summary "48.39 ± 3.31 N" is that of the 20 generated values after rounding to 0.1 N.
3. Each later column follows the next 20 draws of the same stream, in the table's column order: correlations of Day 3 / Day 1, Day 5 / Day 3, Day 7 / Day 5, SSC Day 1, SSC Day 5 − Day 3 and SSC Day 7 − Day 5 peak on draws 20–39, 40–59, 60–79, 80–99, 120–139 and 140–159 (r = +0.98, +0.56, +0.67, +0.83, +0.74, +1.00).
4. Firmness Day 3 ≈ 0.7184 × Day 1 + 1.7156 × z (z = draws 20–39); the largest residual is 0.89 N (B01) against 1.85 N for the best other window start among 0–1099. Day 3 is not reproduced.
5. SSC Day 7 − SSC Day 5 equals 2.7 + 0.55 × z (z = draws 140–159) to within 0.086 °Brix for all 20 bananas, inside the 0.1 °Brix that rounding both columns allows; the best other window start leaves a residual of 0.659. SSC Day 5 is not reproduced, so this is a relation, not a reproduction.
6. The figure comparison above (`figure_comparison.csv`).

## Not explained

- Firmness Days 3, 5 and 7 and SSC Days 1, 3 and 5 are not reproduced at the printed precision. The correlations in observation 3 suggest that each was computed from the previous column and one further block of 20 draws, through a formula not recovered here (for Day 3 the linear fit leaves residuals up to 0.89 N).
- SSC Day 7 cannot be regenerated without SSC Day 5; only the relation in observation 5 is shown.
- A CPU screen with `rngdetect` 0.6.1 (ordered, sorted and trend passes, every generator and seed of its index) of all eight columns and 13 day-to-day differences and ratios matched only Firmness Day 1 (`screen/`).
- Figure 12a shows Day-1 dots at firmness values that Table S1 does not contain, and none at 52.8 N; the source of those plotted values is not known.

## Open checks

- The DI values behind Figure 12 and Figure S1 are not published as numbers, so they could not be checked.
- No earlier version of this work (thesis, preprint, conference paper) was searched for.
- Whether the formula linking the later columns to draws 20–159 can be recovered exactly.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary screen, 2026-12-20).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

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
| F1B1 | JFDS-91-0-s001.pdf [page 3], Table S1 column 1 | `rng = np.random.default_rng(42)`, then `rng.normal(48.5, 3.8, 20)` | — | 0–19 | 20 of 20 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (here NumPy's `Generator.standard_normal`, the ziggurat method, one value per draw).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `table_S1_firmness_ssc.csv` | Table S1 of the Supporting Information, transcribed (20 bananas, Mean and SD rows) |
| `replay.py` | regenerates Firmness Day 1 with NumPy and writes `compare.csv` |
| `compare.csv` | published, exact generated value and difference for each of the 20 cells |
| `checks.py` | summaries, relations of the other columns to the stream, figure comparison |
| `make_overlays.py` | draws Table S1 on Figures 11 and 12a; writes `overlays/` and `figure_comparison.csv` (needs the article PDF in `sources/`) |
| `fetch_sources.py` | downloads the published PDF that the figure scripts read into `sources/` (public PMC Open Access copy, SHA-256 checked); the scripts call it themselves |
| `figure_comparison.csv` | per-series agreement between the figures and Table S1 |
| `overlays/` | `figure_11_overlay.png`, `figure_12a_overlay.png` |
| `screen/` | the columns and derived columns screened, and the screen's output |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python make_overlays.py   # first downloads what it reads into sources/ (fetch_sources.py)
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding; Acknowledgements). "The authors have nothing to report." "Open access funding enabled and organized by CNUDST."
