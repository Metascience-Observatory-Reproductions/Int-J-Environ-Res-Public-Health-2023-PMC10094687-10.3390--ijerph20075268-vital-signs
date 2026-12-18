"""Transcribe the 18 text files of the supplementary zip (ijerph-20-05268-s001.zip) into one CSV.

Each file is a title line (e.g. "Heart rate (HR)"), a blank line, then 100 values, one per line.
The zip is not committed; download it from the PMC Open Access bucket into sources/ first:
    https://pmc-oa-opendata.s3.amazonaws.com/PMC10094687.1/ijerph-20-05268-s001.zip
Writes vital_signs_supplement.csv (column = file name without .txt, values as printed) and
supplement_titles.csv (file name, title line).

Run:  python transcribe_supplement.py
"""
import csv
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ZIP = HERE / "sources" / "ijerph-20-05268-s001.zip"

# the files in the order the stream draws them (see replay.py)
ORDER = ["HR_s", "HR_c", "BF_s", "BF_c", "T_s", "T_c", "OS_s", "OS_c", "TST_s", "TST_c",
         "REMS_s", "REMS_c", "DS_s", "DS_c", "HRV_s", "HRV_c", "S_s", "S_c"]

cols, titles = {}, {}
with zipfile.ZipFile(ZIP) as z:
    names = {Path(n).stem: n for n in z.namelist() if n.endswith(".txt")}
    assert sorted(names) == sorted(ORDER), sorted(names)
    for stem in ORDER:
        lines = z.read(names[stem]).decode("ascii").splitlines()
        titles[stem] = lines[0].strip()
        cols[stem] = [x.strip() for x in lines[1:] if x.strip()]
        assert len(cols[stem]) == 100, (stem, len(cols[stem]))

with open(HERE / "vital_signs_supplement.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["row"] + ORDER)
    for i in range(100):
        w.writerow([i + 1] + [cols[s][i] for s in ORDER])
with open(HERE / "supplement_titles.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["file", "title"])
    for s in ORDER:
        w.writerow([s + ".txt", titles[s]])
print(f"wrote vital_signs_supplement.csv: 18 files x 100 values")

# --- the earlier paper (ref. 58): Del-Valle-Soto et al., IJERPH 2022, 19(16), 9966 (PMC9408693) ------
# Its supplementary file ijerph-19-09966-s001.zip is a RAR archive despite its name; extract it with
#     unrar x sources/earlier_2022/ijerph-19-09966-s001.zip sources/earlier_2022/s001/
# from https://pmc-oa-opendata.s3.amazonaws.com/PMC9408693.1/ijerph-19-09966-s001.zip
EARLIER = HERE / "sources" / "earlier_2022" / "s001"
ORDER_2022 = ["RitmoCardiaco_sinsensores", "RitmoCardiaco_consensores",
              "FrecuenciaRespiratoria_sinsensores", "FrecuenciaRespiratoria_consensores",
              "TemperaturaCorporal_sinsensores", "TemperaturaCorporal_consensores",
              "RitmoSueño_sinsensores", "RitmoSueño_consensores"]
if EARLIER.is_dir():
    cols2 = {}
    for stem in ORDER_2022:
        lines = (EARLIER / (stem + ".txt")).read_bytes().decode("latin-1").splitlines()
        cols2[stem] = [x.strip() for x in lines[1:] if x.strip()]
        assert len(cols2[stem]) == 40, (stem, len(cols2[stem]))
    with open(HERE / "earlier_2022_supplement.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["row"] + ORDER_2022)
        for i in range(40):
            w.writerow([i + 1] + [cols2[s][i] for s in ORDER_2022])
    print("wrote earlier_2022_supplement.csv: 8 files x 40 values")
