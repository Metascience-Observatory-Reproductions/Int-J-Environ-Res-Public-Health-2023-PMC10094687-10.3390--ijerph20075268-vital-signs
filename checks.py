"""Consistency checks on the supplementary data of Del-Valle-Soto et al., IJERPH 2023, 20(7), 5268.

Reads vital_signs_supplement.csv (the 18 files as published) and not_reproduced.csv (written by
replay.py). The generated values used in checks 1-4 and 7 come from the same recipe as replay.py.

Run:  python checks.py      (needs numpy and scipy)
"""
import csv
import itertools
import math
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
ORDER = ["HR_s", "HR_c", "BF_s", "BF_c", "T_s", "T_c", "OS_s", "OS_c", "TST_s", "TST_c",
         "REMS_s", "REMS_c", "DS_s", "DS_c", "HRV_s", "HRV_c", "S_s", "S_c"]
RECIPES = {"HR_s": (55, 49), "HR_c": (62, 32), "BF_s": (13, 8), "BF_c": (12, 6), "T_s": (36.8, 1.0),
           "T_c": (36.5, 0.7), "OS_s": (89, 10), "OS_c": (92, 7), "TST_s": (5, 2), "TST_c": (6, 2),
           "REMS_s": (17, 5), "REMS_c": (20, 5), "DS_s": (8, 8), "DS_c": (10, 10), "HRV_s": (15, -10),
           "HRV_c": (20, -10), "S_s": (4, 8), "S_c": (2, 8)}
SCALE = {f: (10 if f.startswith("T_") else 1) for f in ORDER}   # temperature printed to 0.1

rows = list(csv.DictReader(open(HERE / "vital_signs_supplement.csv")))
pub = {f: np.array([float(r[f]) for r in rows]) for f in ORDER}
u = np.random.RandomState(5489).random_sample(1800)   # MATLAB: rng('default'); rand(1800, 1)
raw = {f: RECIPES[f][0] + RECIPES[f][1] * u[100 * k:100 * k + 100] for k, f in enumerate(ORDER)}
gen = {f: np.round(raw[f] * SCALE[f]) / SCALE[f] for f in ORDER}
ok = {f: np.isclose(pub[f], gen[f], atol=1e-9) for f in ORDER}
miss = list(csv.DictReader(open(HERE / "not_reproduced.csv")))

print("1. Stream layout. File k (0-based, in the order below) is stream positions 100k to 100k + 99:")
print("   " + ", ".join(f"{f} {100 * k}" for k, f in enumerate(ORDER)))
print(f"   First three draws: {u[0]:.4f} {u[1]:.4f} {u[2]:.4f}; HR_s rows 1-3 = round(55 + 49 u) = "
      f"{gen['HR_s'][:3].astype(int).tolist()}, published {pub['HR_s'][:3].astype(int).tolist()}.")
print(f"   Reproduced cells: {sum(int(v.sum()) for v in ok.values())} of 1800.")

print("\n2. The constants. For each file, the integer a and b (tenths for temperature) that reproduce "
      "the most cells,\n   and the most any other integer (a, b) reproduces "
      "(a from min - 15 to max + 15 of the file, |b| up to 60):")
for k, f in enumerate(ORDER):
    s = SCALE[f]
    v = np.round(pub[f] * s).astype(int)
    w = u[100 * k:100 * k + 100]
    counts = []
    for a in range(v.min() - 15 * s, v.max() + 15 * s + 1):
        for b in range(-60, 61):
            if b:
                counts.append(((np.round(a + b * w) == v).sum(), a / s, b / s))
    counts.sort(reverse=True)
    (n1, a1, b1), (n2, a2, b2) = counts[0], counts[1]
    print(f"   {f:7s} best a = {a1:g}, b = {b1:g}: {n1:3d} cells; next best a = {a2:g}, b = {b2:g}: {n2:3d}")

print("\n3. Rounding. Distance of each generated value (times 10 for temperature) from a .5 rounding "
      "boundary:")
d = min(abs((raw[f] * SCALE[f]) % 1 - 0.5).min() for f in ORDER)
print(f"   smallest = {d:.4f}; NumPy's round-half-even and MATLAB's round-half-away give the same 1800 values.")

print("\n4. Range. Reproduced cells and cells that do not reproduce, against each recipe's range:")
n_out = 0
for f in ORDER:
    a, b = RECIPES[f]
    lo, hi = sorted([a, a + b])
    bad = pub[f][~ok[f]]
    out = int(((bad < lo - 1e-9) | (bad > hi + 1e-9)).sum())
    n_out += out
    ins = pub[f][ok[f]]
    print(f"   {f:7s} range {lo:g}-{hi:g}; reproduced {int(ok[f].sum()):3d} cells, {ins.min():g}-{ins.max():g}; "
          f"not reproduced {len(bad):2d}: {sorted(bad.tolist())} ({out} outside the range)")
print(f"   In all, {n_out} of {len(miss)} cells that do not reproduce lie outside the recipe's range.")
last = sum(1 for m in miss if int(m["row"]) >= 98)
print(f"   {last} of the {len(miss)} are in rows 98-100 (3 of the 100 rows); expected about "
      f"{len(miss) * 3 / 100:.1f} if spread evenly.")
higher = sum(1 for m in miss if float(m["published"]) > float(m["generated_as_printed"]))
print(f"   {higher} are higher than the generated value, {len(miss) - higher} lower.")

print("\n5. Table 4 (\"Metric Average without System\" / \"with System\") against the file means "
      "(RR in the paper, BF in the files):")
table4 = {"HR": (73.51, 69.88), "BF": (16.90, 14.59), "T": (37.33, 36.84)}
for m, (p_s, p_c) in table4.items():
    print(f"   {m:3s} paper {p_s:.2f} / {p_c:.2f}; files {pub[m + '_s'].mean():.2f} / {pub[m + '_c'].mean():.2f}")
print(f"   Paper's changes: RR {(1 - 14.59 / 16.90) * 100:.1f}%, HR {(1 - 69.88 / 73.51) * 100:.1f}%, "
      f"T {(1 - 36.84 / 37.33) * 100:.1f}% (text: 13%, 5%, 2%).")

print("\n6. Spearman correlations (Section 4.2). Every pair of the nine metrics with p < 0.05, from the "
      "published files,\n   and the same pairs from the generated (unaltered) values:")
metrics = ["HR", "BF", "T", "OS", "TST", "REMS", "DS", "HRV", "S"]
paper = {("s", "HR", "T"): "-0.331, p 0.001", ("s", "T", "REMS"): "0.221, p 0.027",
         ("s", "BF", "HRV"): "0.211, p 0.035", ("c", "T", "REMS"): "-0.314, p 0.001",
         ("c", "TST", "S"): "negative (no value given)"}
for sc, label in (("s", "without the system"), ("c", "with the system")):
    print(f"   {label}:")
    for m1, m2 in itertools.combinations(metrics, 2):
        r, p = stats.spearmanr(pub[f"{m1}_{sc}"], pub[f"{m2}_{sc}"])
        rg, pg = stats.spearmanr(gen[f"{m1}_{sc}"], gen[f"{m2}_{sc}"])
        key = (sc, m1, m2) if (sc, m1, m2) in paper else (sc, m2, m1)
        if p < 0.05 or key in paper:
            print(f"     {m1:4s}-{m2:4s} files r = {r:+.3f}, p = {p:.3f}; generated r = {rg:+.3f}, "
                  f"p = {pg:.3f}; paper: {paper.get(key, 'not mentioned')}")


def lilliefors_p(x):
    """Kolmogorov-Smirnov D against a normal with the sample mean and SD, and the Dallal-Wilkinson
    (1986) approximation of its Lilliefors p-value (the approximation SPSS uses; valid below 0.1)."""
    n = len(x)
    z = np.sort((x - x.mean()) / x.std(ddof=1))
    cdf = stats.norm.cdf(z)
    i = np.arange(1, n + 1)
    dd = max((i / n - cdf).max(), (cdf - (i - 1) / n).max())
    p = math.exp(-7.01256 * dd * dd * (n + 2.78019) + 2.99587 * dd * math.sqrt(n + 2.78019)
                 - 0.122119 + 0.974598 / math.sqrt(n) + 1.67997 / n)
    return dd, p


print("\n7. Tables 5 and 6, Kolmogorov-Smirnov p-values, against the files (Lilliefors p, "
      "Dallal-Wilkinson approximation;\n   values above 0.1 are shown as > 0.1):")
t56 = {"s": {"HR": 0.021, "BF": 0.037, "T": 0.000, "REMS": 0.010},
       "c": {"HR": 0.002, "BF": 0.000, "T": 0.000, "REMS": 0.010}}
for sc, tab in (("s", "Table 5, without"), ("c", "Table 6, with")):
    for m, pp in t56[sc].items():
        dd, p = lilliefors_p(pub[f"{m}_{sc}"])
        ptxt = f"{p:.3f}" if p < 0.1 else "> 0.1"
        print(f"   {tab:17s} {m:4s} paper p = {pp:.3f}; files D = {dd:.3f}, p = {ptxt}")

print("\n8. Figure 4 (heart rate, box plots by sex) against the heart-rate files. The whisker ends below "
      "were read off\n   the published image (ijerph-20-05268-g004.jpg) to about 0.5 bpm; it shows no "
      "outlier markers.")
fig4 = {"HR_s": ((69, 88), (65, 79)), "HR_c": ((67, 86), (62, 75))}   # (male, female) whisker ends
for f, (male, female) in fig4.items():
    lo, hi = min(male[0], female[0]), max(male[1], female[1])
    v = pub[f]
    out = int(((v < lo) | (v > hi)).sum())
    print(f"   {f}: figure spans {lo}-{hi} bpm (male {male[0]}-{male[1]}, female {female[0]}-{female[1]}); "
          f"file spans {v.min():g}-{v.max():g}, median {np.median(v):g}; {out} of 100 values lie outside {lo}-{hi}.")

print("\n9. Size. Every file holds 100 values. Section 4.2: 50 people (23 women, 27 men), 2 weeks with and "
      "2 weeks without the system,\n   measured \"daily\"; 50 x 14 = 700 measurements per metric and condition.")

print("\n10. The earlier paper (ref. 58: Del-Valle-Soto et al., IJERPH 2022, 19(16), 9966, PMC9408693). Its supplementary")
print("    archive holds 8 files of 40 values (earlier_2022_supplement.csv). Each is 40 consecutive draws of the same")
print("    stream (MATLAB rng('default')), file k at positions 7120 + 40k, as round(a + b u) (temperature to 0.1):")
EARLY = [("RitmoCardiaco_sinsensores", 70, 52, 0), ("RitmoCardiaco_consensores", 60, 40, 0),
         ("FrecuenciaRespiratoria_sinsensores", 14, 8, 0), ("FrecuenciaRespiratoria_consensores", 12, 9, 0),
         ("TemperaturaCorporal_sinsensores", 36.4, 0.9, 1), ("TemperaturaCorporal_consensores", 36.1, 1.1, 1),
         ("RitmoSueño_sinsensores", 55, 15, 0), ("RitmoSueño_consensores", 74, 15, 0)]
rows2 = list(csv.DictReader(open(HERE / "earlier_2022_supplement.csv", encoding="utf-8")))
u2 = np.random.RandomState(5489).random_sample(7440)
total = 0
for k, (f, a, b, dec) in enumerate(EARLY):
    start = 7120 + 40 * k
    g = np.round((a + b * u2[start:start + 40]) * 10 ** dec) / 10 ** dec
    p2 = np.array([float(r[f]) for r in rows2])
    n_ok = int(np.isclose(p2, g, atol=1e-9).sum())
    total += n_ok
    print(f"    {f:36s} positions {start}-{start + 39}  round({a:g} + {b:g} u)  {n_ok} of 40")
print(f"    {total} of 320 values reproduced.")
