"""Replay the supplementary data of Del-Valle-Soto et al., Int. J. Environ. Res. Public Health 2023,
20(7), 5268, from MATLAB's default random stream (Mersenne Twister, seed 5489), using NumPy only.

MATLAB's `rand` after `rng('default')` gives the same doubles as NumPy's legacy
`RandomState(5489).random_sample()`; that stream has not changed between NumPy versions.

Each of the 18 supplementary files (ijerph-20-05268-s001.zip; "_s" = without the system, "_c" = with
it, see the README) is 100 consecutive draws of that one stream, file k (in the order below) taking
draws 100*k to 100*k + 99, mapped as round(a + b * u) (an integer; temperature to 1 decimal).
A published cell is "reproduced" when it equals the generated value rounded as printed. Cells that
do not reproduce are written to not_reproduced.csv; their number per file is fixed below, so the
script fails if any other cell stops matching.

Run:  python replay.py     (writes compare.csv and not_reproduced.csv; exit status 0 on success)
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
N = 100

# file: (a, b, decimals printed); file k in this order uses stream positions 100*k .. 100*k + 99
RECIPES = {
    "HR_s":   (55, 49, 0),      # heart rate without the system, 55-104
    "HR_c":   (62, 32, 0),      # heart rate with the system, 62-94
    "BF_s":   (13, 8, 0),       # breathing frequency, 13-21
    "BF_c":   (12, 6, 0),       # 12-18
    "T_s":    (36.8, 1.0, 1),   # temperature, 36.8-37.8
    "T_c":    (36.5, 0.7, 1),   # 36.5-37.2
    "OS_s":   (89, 10, 0),      # oxygen saturation, 89-99
    "OS_c":   (92, 7, 0),       # 92-99
    "TST_s":  (5, 2, 0),        # total sleep time, 5-7
    "TST_c":  (6, 2, 0),        # 6-8
    "REMS_s": (17, 5, 0),       # REM sleep, 17-22
    "REMS_c": (20, 5, 0),       # 20-25
    "DS_s":   (8, 8, 0),        # deep sleep, 8-16
    "DS_c":   (10, 10, 0),      # 10-20
    "HRV_s":  (15, -10, 0),     # heart rate variability, 15 down to 5
    "HRV_c":  (20, -10, 0),     # 20 down to 10
    "S_s":    (4, 8, 0),        # snoring, 4-12
    "S_c":    (2, 8, 0),        # 2-10
}

# Number of cells per file that differ from the generated value (README, "Not explained").
EXPECTED_NOT_REPRODUCED = {
    "HR_s": 7, "HR_c": 17, "BF_s": 16, "BF_c": 9, "T_s": 7, "T_c": 7, "OS_s": 8, "OS_c": 9,
    "TST_s": 5, "TST_c": 7, "REMS_s": 13, "REMS_c": 9, "DS_s": 11, "DS_c": 7, "HRV_s": 6,
    "HRV_c": 7, "S_s": 15, "S_c": 10,
}

# --- the stream: one MATLAB session after rng('default') ------------------------------------
u = np.random.RandomState(5489).random_sample(N * len(RECIPES))   # MATLAB: rng('default'); u = rand(1800, 1)

rows = list(csv.DictReader(open(HERE / "vital_signs_supplement.csv")))
compare, missing = [], []
failed = False
print(f"{'file':7s} {'stream':>9s}  {'recipe':24s} reproduced")
for k, (name, (a, b, dec)) in enumerate(RECIPES.items()):
    start = N * k
    gen = a + b * u[start:start + N]
    ok_count = 0
    for i, r in enumerate(rows):
        text = r[name]
        pub, g = float(text), float(gen[i])
        as_printed = round(g, dec)
        rec = {"file": name, "row": i + 1, "stream_position": start + i, "published": text,
               "generated": repr(g), "diff": "0" if pub == g else f"{pub - g:.2e}"}
        if pub == as_printed:
            ok_count += 1
            compare.append(rec)
        else:
            rec["generated_as_printed"] = f"{as_printed:.{dec}f}"
            missing.append(rec)
    if N - ok_count != EXPECTED_NOT_REPRODUCED[name]:
        failed = True
    form = f"round({a:g} {'+' if b > 0 else '-'} {abs(b):g} * u{', 1' if dec else ''})"
    print(f"{name:7s} {start:4d}-{start + N - 1:<4d}  {form:24s} {ok_count:3d} of {N}")

with open(HERE / "compare.csv", "w", newline="") as f:
    w = csv.DictWriter(f, ["file", "row", "stream_position", "published", "generated", "diff"])
    w.writeheader()
    w.writerows(compare)
with open(HERE / "not_reproduced.csv", "w", newline="") as f:
    w = csv.DictWriter(f, ["file", "row", "stream_position", "published", "generated_as_printed",
                           "generated", "diff"])
    w.writeheader()
    w.writerows(missing)

n_all = N * len(RECIPES)
n_expected = sum(EXPECTED_NOT_REPRODUCED.values())
print(f"\n{len(missing)} of {n_all} published values differ from the generated value "
      f"(listed in not_reproduced.csv; expected {n_expected}).")
print(f"{len(compare)} of {n_all - n_expected} claimed values reproduced "
      f"({n_all} values in 18 files examined).")
sys.exit(1 if failed or len(compare) != n_all - n_expected else 0)
