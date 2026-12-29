"""Draw the Table S1 values on Figures 11 and 12a of the article and count the agreement.

Both figures are raster images inside the article PDF (sources/10.1111--1750-3841.71671.pdf,
from the PMC Open Access bucket; not redistributed). Axis calibration uses only the figures' own
labelled tick marks, measured in the embedded image's pixels (constants below).

Figure 11 plots the mean +/- SD of each Table S1 column (firmness on the left axis, SSC on the
right). The script recomputes them from table_S1_firmness_ssc.csv, draws them as open markers with
caps, and reads the published error-bar ends off the image (the topmost and bottommost pixel of the
bar's colour on the bar's centre line).

Figure 12a plots, for each banana and day, dispersion index (DI) against firmness. DI is not in
Table S1, so only the x positions can be compared: the script finds the plotted dots of each
day's colour, and draws a vertical line at each Table S1 firmness value through that day's dots.
A dot that sits on a line has the firmness of some Table S1 row of that day.

Red: Firmness Day 1, the column replay.py reproduces. Blue: the other Table S1 columns.
Writes overlays/figure_11_overlay.png, overlays/figure_12a_overlay.png and figure_comparison.csv.
"""
import csv
from pathlib import Path

import fitz
import matplotlib
import numpy as np
from scipy import ndimage as ndi
from scipy.cluster.vq import kmeans2

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

import fetch_sources

fetch_sources.fetch()   # downloads what this script reads into sources/, if it is not there

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.1111--1750-3841.71671.pdf"
OUT = HERE / "overlays"
TABLE = HERE / "table_S1_firmness_ssc.csv"
GEN = "NumPy default_rng(42): 48.5 + 3.8 z, draws 0-19"
DAYS = [1, 3, 5, 7]

# ---- Figure 11 (PDF page 13, first image, 1000 x 774 px) ---------------------------------
# Left axis: the "50" and "10" tick marks (rows 54.5 and 621.56). Right axis: the "20" and "4"
# tick marks (rows 19.5 and 657.1). x axis: the "1" and "7" tick marks (columns 158.54, 831.54).
F11_FIRM = ((54.5, 50.0), (621.56, 10.0))
F11_SSC = ((19.5, 20.0), (657.1, 4.0))
F11_DAY = ((158.54, 1.0), (831.54, 7.0))
F11_TOL = {"firm": 0.15, "ssc": 0.06}   # 2 px of the image in each axis's units

# ---- Figure 12 (PDF page 14, first image, 1400 x 2331 px); panel (a) only ---------------------
# x axis of panel (a): the "10" and "50" tick marks (columns 256.5 and 1245.5).
F12_X = ((256.5, 10.0), (1245.5, 50.0))
F12_PLOT = (30, 970, 200, 1360)          # rows, columns inside the frame of panel (a)
F12_LEGEND = (40, 370, 1020, 1360)       # legend box of panel (a), excluded from dot detection
F12_CROP = (0, 0, 1400, 1150)            # x0, y0, x1, y1 of the overlay crop
F12_TOL = 0.2                            # N, about 5 px; a dot is about 20 px (0.8 N) wide
F12_DOT_AREA = {"green": 262, "blue": 265, "orange": 185, "red": 190}   # px of one dot's mask


def cal(c, v):
    (p0, v0), (p1, v1) = c
    return p0 + (np.asarray(v, float) - v0) * (p1 - p0) / (v1 - v0)


def inv(c, p):
    (p0, v0), (p1, v1) = c
    return v0 + (np.asarray(p, float) - p0) * (v1 - v0) / (p1 - p0)


def image(page):
    doc = fitz.open(PDF)
    pix = fitz.Pixmap(doc, doc[page].get_images()[0][0])
    if pix.n - pix.alpha != 3:
        pix = fitz.Pixmap(fitz.csRGB, pix)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, :3]


def masks(img):
    R, G, B = (img[..., i].astype(int) for i in range(3))
    return {"green": (G > R + 40) & (G > B + 40), "blue": (B > R + 60) & (B > G + 60),
            "orange": (R > 180) & (G > 100) & (G < 200) & (B < 90) & (R > G + 40),
            "red": (R > 170) & (G < 80) & (B < 80), "pink": (R > 150) & (G < 120) & (B > 60) & (R > G + 60)}


table = list(csv.DictReader(open(TABLE, encoding="utf-8")))
rows = [r for r in table if r["Banana"].startswith("B")]
cols = list(table[0])[1:]
vals = {c: np.array([float(r[c]) for r in rows]) for c in cols}
reproduced = {r["Banana"] for r in csv.DictReader(open(HERE / "compare.csv", encoding="utf-8"))}
REP_COL = "Firmness Day 1 (N)"
assert len(reproduced) == 20
OUT.mkdir(exist_ok=True)
comparison = []


def two_panels(img, extent, title):
    x0, y0, x1, y1 = extent
    w, h = x1 - x0, y1 - y0
    scale = 1.45 if w < 1200 else 1.0
    top, bottom = 80, 110                      # title and legend bands, output pixels
    H = h * scale + top + bottom
    fig = plt.figure(figsize=(2 * w * scale / 100, H / 100), dpi=100)
    hb = h * scale / H
    axs = [fig.add_axes((0, bottom / H, 0.5, hb)), fig.add_axes((0.5, bottom / H, 0.5, hb))]
    for a in axs:
        a.imshow(img[y0:y1, x0:x1], extent=(x0, x1, y1, y0), interpolation="lanczos")
        a.set_xlim(x0, x1)
        a.set_ylim(y1, y0)
        a.axis("off")
    axs[0].set_title("published", fontsize=12)
    fig.suptitle(title, fontsize=15, y=0.99)
    return fig, axs


# ---- Figure 11 -------------------------------------------------------------------------------
img = image(12)
mk = masks(img)
fig, axs = two_panels(img, (0, 0, img.shape[1], img.shape[0]), "")
ax = axs[1]
n_ok = n_all = 0
for k, c in enumerate(cols):
    firm = c.startswith("Firmness")
    day = DAYS[k % 4]
    v = vals[c]
    m, s = v.mean(), v.std(ddof=1)
    cy = F11_FIRM if firm else F11_SSC
    x = float(cal(F11_DAY, day))
    colour = "red" if c == REP_COL else "blue"
    # published error-bar ends: extent of the series colour on the bar's centre line
    line = (mk["green"] if firm else mk["pink"])[:, int(round(x)) - 1:int(round(x)) + 2].any(1)
    ys = np.where(line)[0]
    top, bot = float(inv(cy, ys.min() + 1.5)), float(inv(cy, ys.max() - 1.5))   # cap centres
    d_hi, d_lo = top - (m + s), bot - (m - s)
    tol = F11_TOL["firm" if firm else "ssc"]
    ok = int(abs(d_hi) <= tol) + int(abs(d_lo) <= tol)
    n_ok += ok
    n_all += 2
    unit = "N" if firm else "°Brix"
    comparison.append(dict(figure="Fig. 11", series=c, what="error-bar ends (mean ± SD)", n=2, agree=ok,
                           tolerance=f"{tol} {unit}",
                           note=f"published {bot:.2f}-{top:.2f}, file {m - s:.2f}-{m + s:.2f} {unit}"))
    off = -26 if firm else 26
    ym, yl, yh = cal(cy, [m, m - s, m + s])
    ax.plot([x + off, x + off], [yl, yh], color=colour, lw=1.6, zorder=6)
    for yy in (yl, yh):
        ax.plot([x + off - 9, x + off + 9], [yy, yy], color=colour, lw=1.6, zorder=6)
    ax.plot([x + off], [ym], marker="o", ms=8, mfc="none", mec=colour, mew=1.8, zorder=7)
    for yy in (yl, yh):   # dotted guide from the recomputed end to the published bar
        ax.plot([x + off, x], [yy, yy], color=colour, lw=0.8, ls=":", zorder=6)
    if c == REP_COL:
        ax.text(x + off + 30, yl + 30, "draws 0-19, 48.5 + 3.8 z", color="red", fontsize=9, ha="left",
                va="top", zorder=8, bbox=dict(fc="white", ec="none", alpha=0.8, pad=1))
ax.plot([], [], color="red", marker="o", mfc="none", label="Firmness Day 1: mean ± SD of Table S1 (reproduced cells)")
ax.plot([], [], color="blue", marker="o", mfc="none", label="other Table S1 columns: mean ± SD")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.0), fontsize=9, ncol=2, frameon=False)
axs[1].set_title("Table S1 mean ± SD drawn beside each published bar (dotted: level of each end)", fontsize=11)
fig.suptitle(f"Fig. 11: {n_ok} of {n_all} error-bar ends equal the Table S1 mean ± SD "
             f"(±{F11_TOL['firm']} N, ±{F11_TOL['ssc']} °Brix)", fontsize=15, y=0.99)
fig.savefig(OUT / "figure_11_overlay.png", dpi=100)
plt.close(fig)

# ---- Figure 12a ------------------------------------------------------------------------------
img = image(13)
mk = masks(img)
r0, r1, c0, c1 = F12_PLOT
dots = {}
for name in ["green", "blue", "orange", "red"]:
    m = np.zeros_like(mk[name])
    m[r0:r1, c0:c1] = mk[name][r0:r1, c0:c1]
    l0, l1, k0, k1 = F12_LEGEND
    m[l0:l1, k0:k1] = False
    m = ndi.binary_fill_holes(ndi.binary_closing(m, iterations=2))
    lab, n = ndi.label(m)
    cents = []
    for i in range(1, n + 1):
        ys, xs = np.where(lab == i)
        k = int(round(len(xs) / F12_DOT_AREA[name]))   # overlapping dots form one blob
        if k < 1:
            continue
        if k == 1:
            cents.append((xs.mean(), ys.mean()))
        else:
            cc, _ = kmeans2(np.c_[xs, ys].astype(float), k, minit="++", seed=1)
            cents += [tuple(q) for q in cc]
    dots[name] = np.array(cents)

fig, axs = two_panels(img, F12_CROP, "")
ax = axs[1]
tot_file = tot_ok = 0
for k, name in enumerate(["green", "blue", "orange", "red"]):
    c = cols[k]
    fv = vals[c]
    d = dots[name]
    dx = inv(F12_X, d[:, 0])
    # greedy one-to-one pairing of file values and dots by x distance
    pairs = sorted((abs(a - b), i, j) for i, a in enumerate(fv) for j, b in enumerate(dx))
    used_f, used_d = set(), set()
    for dist, i, j in pairs:
        if dist <= F12_TOL and i not in used_f and j not in used_d:
            used_f.add(i)
            used_d.add(j)
    colour = "red" if c == REP_COL else "blue"
    ylo, yhi = d[:, 1].min() - 22, d[:, 1].max() + 22
    for i, v in enumerate(fv):
        xx = float(cal(F12_X, v))
        ax.plot([xx, xx], [ylo, yhi], color=colour, lw=0.9, alpha=0.85, zorder=6,
                ls="-" if i in used_f else "--")
    for j, (x, y) in enumerate(d):
        if j not in used_d:
            ax.add_patch(plt.Circle((x, y), 16, fill=False, ec="0.35", lw=1.8, zorder=7))
    nf_miss = [f"{v:.1f}" for i, v in enumerate(fv) if i not in used_f]
    nd_miss = [f"{v:.1f}" for j, v in enumerate(dx) if j not in used_d]
    tot_file += len(fv)
    tot_ok += len(used_f)
    comparison.append(dict(figure="Fig. 12a", series=c, what="file values with a plotted dot at their x",
                           n=len(fv), agree=len(used_f), tolerance=f"{F12_TOL} N",
                           note=f"{len(d)} dots found; file values without a dot: {', '.join(nf_miss) or 'none'}; "
                                f"dots without a file value (x, N): {', '.join(nd_miss) or 'none'}"))
    if c == REP_COL:
        ax.text(float(cal(F12_X, 47)), yhi + 8, "draws 0-19, 48.5 + 3.8 z", color="red", fontsize=9,
                ha="center", va="top", zorder=8, bbox=dict(fc="white", ec="none", alpha=0.8, pad=1))
ax.plot([], [], color="red", label="Firmness Day 1 value in Table S1 (reproduced cell)")
ax.plot([], [], color="blue", label="Firmness Day 3, 5, 7 value in Table S1")
ax.plot([], [], color="0.4", ls="--", label="dashed: no plotted dot within ±0.2 N")
ax.plot([], [], color="0.35", marker="o", mfc="none", ls="none", ms=10, label="plotted dot with no Table S1 value within ±0.2 N")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.0), fontsize=10, ncol=2, frameon=False)
axs[1].set_title("vertical lines at the Table S1 firmness values of each day", fontsize=12)
fig.suptitle(f"Fig. 12a: {tot_ok} of {tot_file} Table S1 firmness values have a plotted dot at their x (±{F12_TOL} N); "
             f"Day 1: {comparison[-4]['agree']} of 20", fontsize=15, y=0.99)
fig.savefig(OUT / "figure_12a_overlay.png", dpi=100)
plt.close(fig)

with open(HERE / "figure_comparison.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, list(comparison[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(comparison)
for r in comparison:
    print(f"{r['figure']:9s} {r['series']:20s} {r['agree']} of {r['n']}  {r['note']}")
