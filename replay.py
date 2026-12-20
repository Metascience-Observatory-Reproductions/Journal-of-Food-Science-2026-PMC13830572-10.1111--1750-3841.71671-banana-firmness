"""Regenerate the "Firmness Day 1 (N)" column of Table S1 (Supporting Information of
Ben Bechir and Alresheedi, J Food Sci 2026) with NumPy and compare it with the published values.

Recipe: rng = np.random.default_rng(42); 48.5 + 3.8 * rng.standard_normal(20), rounded to 0.1 N
(the same numbers as rng.normal(48.5, 3.8, 20)). Draw i is banana B(i+1).

Writes compare.csv (published, exact generated value, diff = published - generated) and exits
non-zero unless every one of the 20 cells equals the generated value rounded to 0.1.
"""
import csv
import sys
from decimal import ROUND_HALF_EVEN, Decimal
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TABLE = HERE / "table_S1_firmness_ssc.csv"
COLUMN = "Firmness Day 1 (N)"

rng = np.random.default_rng(42)            # NumPy Generator (PCG64), seed 42
firmness_day1 = 48.5 + 3.8 * rng.standard_normal(20)


def printed(x):
    """The generated value as Table S1 prints it: one decimal place."""
    return float(Decimal(repr(float(x))).quantize(Decimal("0.1"), rounding=ROUND_HALF_EVEN))


rows = [r for r in csv.DictReader(open(TABLE, encoding="utf-8")) if r["Banana"].startswith("B")]
assert len(rows) == 20

out, ok = [], 0
for i, r in enumerate(rows):
    pub = float(r[COLUMN])
    gen = float(firmness_day1[i])
    d = pub - gen
    ok += printed(gen) == pub
    out.append({"Banana": r["Banana"], "draw": i, "published": r[COLUMN], "generated": repr(gen),
                "diff": "0" if d == 0 else f"{d:.2e}"})

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(out[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(out)

worst = max(abs(float(o["published"]) - float(o["generated"])) for o in out)
print("Table S1, Firmness Day 1 (N), bananas B01-B20")
print("generator: np.random.default_rng(42).standard_normal(20), draws 0-19; value = 48.5 + 3.8 * z")
print(f"largest |published - generated| = {worst:.4f} N (printed step 0.1 N)")
print(f"{ok} of {len(out)} Firmness Day 1 values reproduced at the printed precision.")
sys.exit(0 if ok == len(out) else 1)
