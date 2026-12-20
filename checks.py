"""Consistency checks on Table S1 that need nothing beyond NumPy.

Prints numbered observations. The generator is used only to describe how the other seven
columns relate to the stream that reproduces "Firmness Day 1 (N)"; none of those columns is
reproduced at the printed precision.
"""
import csv
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
rows = list(csv.DictReader(open(HERE / "table_S1_firmness_ssc.csv", encoding="utf-8")))
cols = list(rows[0])[1:]
data = {c: np.array([float(r[c]) for r in rows if r["Banana"].startswith("B")]) for c in cols}
text = {c: [r[c] for r in rows if r["Banana"].startswith("B")] for c in cols}


def half_up(x, places=2):
    return float(Decimal(str(x)).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP))


def exact_mean(c):
    """Mean of the printed values in exact decimal arithmetic (no binary rounding)."""
    return sum(Decimal(t) for t in text[c]) / len(text[c])
mean_row = {c: float(next(r for r in rows if r["Banana"] == "Mean")[c]) for c in cols}
sd_row = {c: float(next(r for r in rows if r["Banana"] == "SD")[c]) for c in cols}

# Mean +/- SD quoted in Results and Discussion ("Mean firmness decreased progressively from
# 48.39 +/- 3.31 N at Day 1 ..."; "SSC increased from 5.46 +/- 0.37 degrees Brix at Day 1 ...").
TEXT = {"Firmness Day 1 (N)": (48.39, 3.31), "Firmness Day 3 (N)": (34.95, 2.95),
        "Firmness Day 5 (N)": (21.57, 1.74), "Firmness Day 7 (N)": (11.55, 1.05),
        "SSC Day 1 (°Brix)": (5.46, 0.37), "SSC Day 3 (°Brix)": (10.49, 0.60),
        "SSC Day 5 (°Brix)": (15.80, 1.03), "SSC Day 7 (°Brix)": (18.36, 1.04)}

z = np.random.default_rng(42).standard_normal(1200)   # the stream behind Firmness Day 1
n = 0


def obs(text):
    global n
    n += 1
    print(f"\n{n}. {text}")


# 1. summaries ------------------------------------------------------------------------
obs("Mean and SD (n-1) of the 20 printed rows of each Table S1 column, rounded half up to two "
    "decimals, against the table's Mean/SD rows and the Results text:")
all_ok = True
for c in cols:
    em, s = exact_mean(c), data[c].std(ddof=1)
    m = half_up(em)
    ok = m == mean_row[c] == TEXT[c][0] and half_up(s) == sd_row[c] == TEXT[c][1]
    all_ok &= ok
    print(f"   {c:20s} exact mean {str(em):7s} -> {m:6.2f} ± {s:5.3f}   table {mean_row[c]:6.2f} ± "
          f"{sd_row[c]:4.2f}   text {TEXT[c][0]:6.2f} ± {TEXT[c][1]:4.2f}   {'equal' if ok else 'DIFFERENT'}")
print(f"   all 8 columns agree: {all_ok}. Two exact means end in 5 (48.385, 18.355): the table and text "
      "round them up, as a spreadsheet does.")

# 2. Day-1 firmness: generated values and their summary --------------------------------
g = 48.5 + 3.8 * z[:20]
g2 = np.random.default_rng(42).normal(48.5, 3.8, 20)
obs("Firmness Day 1: the 20 generated values before rounding have mean "
    f"{g.mean():.4f} and SD {g.std(ddof=1):.4f} (that is {half_up(g.mean())} ± {half_up(g.std(ddof=1))}); "
    f"the 20 printed values give {half_up(exact_mean(cols[0]))} ± {half_up(data[cols[0]].std(ddof=1))}, "
    "the paper's \"48.39 ± 3.31 N\". So the reported Day-1 summary is that of the generated values "
    "after rounding to 0.1 N. "
    f"rng.normal(48.5, 3.8, 20) gives numbers identical to 48.5 + 3.8 * standard_normal(20): "
    f"{bool(np.array_equal(g, g2))}.")

# 3. how the other columns relate to the next draws of the same stream ------------------
obs("Correlation of each later column with consecutive 20-draw windows of the same stream "
    "(window k = draws 20k to 20k+19). Firmness columns are taken as the ratio to the previous "
    "day, SSC Day 1 as printed, later SSC columns as the increase over the previous day:")
F = [data[c] for c in cols]
series = {"Firmness Day 3 / Day 1": F[1] / F[0], "Firmness Day 5 / Day 3": F[2] / F[1],
          "Firmness Day 7 / Day 5": F[3] / F[2], "SSC Day 1": F[4], "SSC Day 3 - Day 1": F[5] - F[4],
          "SSC Day 5 - Day 3": F[6] - F[5], "SSC Day 7 - Day 5": F[7] - F[6]}
print("   " + " " * 24 + "".join(f"  w{k}  " for k in range(8)))
for name, v in series.items():
    rs = [np.corrcoef(v, z[20 * k:20 * k + 20])[0, 1] for k in range(8)]
    print(f"   {name:24s}" + "".join(f"{r:+6.2f} " for r in rs))
print("   In six of the seven rows the largest correlation falls on window 1, 2, 3, 4, 6 and 7 in turn,"
      " the table's column order with one window per column (SSC Day 3 - Day 1 peaks on window 4,"
      " with +0.32 on window 5). Only Day 3 / Day 1 (+0.98) and SSC Day 7 - Day 5 (+1.00) are close"
      " to exact; observations 4 and 5 test them.")


def best_windows(y, X0, label):
    res = []
    for off in range(0, 1100):
        X = np.c_[X0, z[off:off + 20]]
        b, *_ = np.linalg.lstsq(X, y, rcond=None)
        res.append((np.abs(y - X @ b).max(), off, b))
    res.sort(key=lambda t: t[0])
    best = res[0]
    other = next(r for r in res if abs(r[1] - best[1]) >= 1)
    print(f"   {label}: best window draws {best[1]}-{best[1] + 19}, largest residual "
          f"{best[0]:.3f}; best other start {other[1]}, largest residual {other[0]:.3f}")
    return best


obs("Firmness Day 3 against Firmness Day 1 and a 20-draw window (least squares, any start 0-1099):")
b = best_windows(F[1], np.c_[np.ones(20), F[0]], "Day 3 = c + a*Day1 + s*z")
print(f"   fit: Day 3 = {b[2][0]:.3f} + {b[2][1]:.4f} x Day 1 + {b[2][2]:.4f} x z. "
      "The largest residual is far above the 0.05 N rounding of the table, so Day 3 is not "
      "reproduced; the window is draws 20-39, directly after the Day-1 draws.")
res = F[1] - np.c_[np.ones(20), F[0], z[20:40]] @ b[2]
print("   residual per banana (N): " + " ".join(f"{r:+.2f}" for r in res))

obs("SSC Day 7 minus SSC Day 5 against a 20-draw window (least squares, any start 0-1099):")
b = best_windows(F[7] - F[6], np.ones((20, 1)), "SSC7 - SSC5 = c + s*z")
r = (F[7] - F[6]) - (2.7 + 0.55 * z[140:160])
print(f"   with round constants 2.7 + 0.55 z (draws 140-159): largest |difference| {np.abs(r).max():.3f} "
      "°Brix, within the 0.1 °Brix that rounding both columns to 0.1 allows, for all 20 bananas.")
print("   SSC Day 5 itself is not reproduced, so SSC Day 7 cannot be regenerated at its printed "
      "precision; this is a relation, not a reproduction.")

# 4. figure comparison ---------------------------------------------------------------
fc = HERE / "figure_comparison.csv"
if fc.exists():
    obs("Figures 11 and 12a compared with Table S1 (figure_comparison.csv, written by make_overlays.py):")
    for r in csv.DictReader(open(fc, encoding="utf-8")):
        print(f"   {r['figure']:9s} {r['series']:22s} {r['what']:38s} {r['agree']:>3s} of {r['n']:>2s} "
              f"(±{r['tolerance']}); {r['note']}")
print()
