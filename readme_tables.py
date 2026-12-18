"""Print the README's "Published vs generated values" table from compare.csv and not_reproduced.csv.

Run after replay.py:  python readme_tables.py
"""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORDER = ["HR_s", "HR_c", "BF_s", "BF_c", "T_s", "T_c", "OS_s", "OS_c", "TST_s", "TST_c",
         "REMS_s", "REMS_c", "DS_s", "DS_c", "HRV_s", "HRV_c", "S_s", "S_c"]
SHOW = [1, 2, 3, 100]
cells = {}
for r in csv.DictReader(open(HERE / "compare.csv")):
    dec = 1 if r["file"].startswith("T_") else 0
    cells[(r["file"], int(r["row"]))] = (r["published"], f"{round(float(r['generated']), dec):.{dec}f}", "")
for r in csv.DictReader(open(HERE / "not_reproduced.csv")):
    cells[(r["file"], int(r["row"]))] = (r["published"], r["generated_as_printed"], "*")

print("<table>")
print('<tr><th rowspan="2">file (.txt)</th><th rowspan="2">stream positions</th>'
      + "".join(f'<th colspan="2">row {i}</th>' for i in SHOW) + "</tr>")
print("<tr>" + "<th>published</th><th>generated</th>" * len(SHOW) + "</tr>")
for k, f in enumerate(ORDER):
    tds = ""
    for i in SHOW:
        p, g, star = cells[(f, i)]
        tds += f"<td>{p}{star}</td><td>{g}</td>"
    print(f"<tr><td>{f}</td><td>{100 * k}-{100 * k + 99}</td>{tds}</tr>")
print("</table>")
