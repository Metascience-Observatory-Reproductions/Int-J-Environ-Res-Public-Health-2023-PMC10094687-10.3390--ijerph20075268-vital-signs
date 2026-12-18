# Reproducing data in "Comparison of Collaborative and Cooperative Schemes in Sensor Networks for Non-Invasive Monitoring of People at Home" with a random number generator

**Summary**

- The article's only supplementary file holds 18 text files of 100 integer values each (temperature to one decimal): nine vital-sign metrics (heart rate, breathing frequency, temperature, oxygen saturation, total sleep time, REM sleep, deep sleep, heart rate variability, snoring), each without (`_s`) and with (`_c`) the monitoring system. 1,630 of the 1,800 values equal MATLAB's default random stream (`rng('default')`, Mersenne Twister seed 5489) as `round(a + b * rand)` with round constants, for example `round(92 + 7 * rand)` for oxygen saturation.
- The 18 files are 100 consecutive draws each of one stream, in file order: heart rate without the system is draws 0-99, heart rate with it draws 100-199, and so on to snoring with the system at draws 1700-1799.
- The paper presents the values as daily measurements of "50 people between 50 and 70 who live alone", made with "standard medical equipment" and a smartwatch. It says "The data presented in this study are available in Supplementary Material." It does not say they were simulated or generated.
- The paper's statistics are computed from these files. Three of its four Spearman correlations and 7 of its 8 Kolmogorov-Smirnov p-values (Tables 5 and 6) come out exactly. Of the 170 values that do not reproduce, 92 lie outside the range of their file's recipe.
- The supplementary files of the authors' earlier paper (ref. 58, IJERPH 2022) also come from this stream: 320 of 320 values, draws 7120-7439.

## Paper

Carolina Del-Valle-Soto, Leonardo J. Valdivia, Juan Carlos López-Pimentel, Paolo Visconti. "Comparison of Collaborative and Cooperative Schemes in Sensor Networks for Non-Invasive Monitoring of People at Home". *International Journal of Environmental Research and Public Health* 20(7), 5268 (2023). DOI: [10.3390/ijerph20075268](https://doi.org/10.3390/ijerph20075268). Europe PMC: [PMC10094687](https://europepmc.org/article/PMC/PMC10094687).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** The article's supplementary file `ijerph-20-05268-s001.zip` ([MDPI](https://www.mdpi.com/article/10.3390/ijerph20075268/s1), or the PMC copy at `https://pmc-oa-opendata.s3.amazonaws.com/PMC10094687.1/ijerph-20-05268-s001.zip`) contains 18 text files such as `OS_c.txt`. Each starts with a title line (`Oxygen saturation (OS)`) and a blank line, followed by 100 numbers, one per line. `vital_signs_supplement.csv` in this repository is a transcription of all 18 files (column = file name, `row` = value number 1-100), so you can check it against the originals. `transcribe_supplement.py` made it.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Int-J-Environ-Res-Public-Health-2023-PMC10094687-10.3390--ijerph20075268-vital-signs.git
   cd Int-J-Environ-Res-Public-Health-2023-PMC10094687-10.3390--ijerph20075268-vital-signs
   ```
3. **Install.** Python 3 and:
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy `RandomState(5489).random_sample()`, which gives the same doubles as MATLAB's `rand` after `rng('default')`. That stream has not changed between NumPy versions. `replay.m` runs in MATLAB or GNU Octave.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   file       stream  recipe                   reproduced
   HR_s       0-99    round(55 + 49 * u)        93 of 100
   HR_c     100-199   round(62 + 32 * u)        83 of 100
   BF_s     200-299   round(13 + 8 * u)         84 of 100
   BF_c     300-399   round(12 + 6 * u)         91 of 100
   T_s      400-499   round(36.8 + 1 * u, 1)    93 of 100
   T_c      500-599   round(36.5 + 0.7 * u, 1)  93 of 100
   OS_s     600-699   round(89 + 10 * u)        92 of 100
   OS_c     700-799   round(92 + 7 * u)         91 of 100
   TST_s    800-899   round(5 + 2 * u)          95 of 100
   TST_c    900-999   round(6 + 2 * u)          93 of 100
   REMS_s  1000-1099  round(17 + 5 * u)         87 of 100
   REMS_c  1100-1199  round(20 + 5 * u)         91 of 100
   DS_s    1200-1299  round(8 + 8 * u)          89 of 100
   DS_c    1300-1399  round(10 + 10 * u)        93 of 100
   HRV_s   1400-1499  round(15 - 10 * u)        94 of 100
   HRV_c   1500-1599  round(20 - 10 * u)        93 of 100
   S_s     1600-1699  round(4 + 8 * u)          85 of 100
   S_c     1700-1799  round(2 + 8 * u)          90 of 100

   170 of 1800 published values differ from the generated value (listed in not_reproduced.csv; expected 170).
   1630 of 1630 claimed values reproduced (1800 values in 18 files examined).
   ```
   Success means the last line reads `1630 of 1630 claimed values reproduced` and the exit status is 0. The script writes `compare.csv` (published, generated and diff for every reproduced cell) and `not_reproduced.csv` (the 170 other cells, with the generated value as it would be printed).
5. **Check it by hand, without this repository's code.** In a plain Python session:
   ```python
   import numpy as np
   u = np.random.RandomState(5489).random_sample(1200)        # MATLAB: rng('default'); u = rand(1200, 1)
   print([float(round(36.8 + 1.0 * x, 1)) for x in u[400:403]])  # T_s, values 1-3
   print([int(round(92 + 7 * x)) for x in u[700:703]])         # OS_c, values 1-3
   print([int(round(20 + 5 * x)) for x in u[1100:1103]])       # REMS_c, values 1-3
   ```
   prints
   ```
   [37.2, 36.9, 37.4]
   [96, 98, 94]
   [24, 23, 20]
   ```
   These are values 1-3 of `T_s.txt` (37.2, 36.9, 37.4), of `OS_c.txt` (96, 98, 94) and of `REMS_c.txt` (24, 23, 20).
6. **The other language.** `octave --no-gui --quiet replay.m` (or `replay` in MATLAB) ends with `1630 of 1630 claimed values reproduced in MATLAB/Octave (1800 values in 18 files examined).`

## Dataset

The supplementary zip is the article's only data file. Its 18 files are named `<metric>_s.txt` and `<metric>_c.txt`. The suffixes are read here as Spanish *sin* (without) and *con* (with) the system. The earlier paper's supplement names its files `_sinsensores` and `_consensores`, and Table 4's "with System" breathing rate, 14.59, is the mean of `BF_c` (check 5). What the paper says:

- Data Availability Statement: "The data presented in this study are available in Supplementary Material."
- Section 4.2: "We experimented for 2 weeks with the sensor monitoring system and 2 weeks without the system. We carried out tests in the homes of 50 people between 50 and 70 who live alone. Of these people, 23 were women and 27 were men."
- Section 4.2: "For this experimentation, we consider the measurement daily and at the same time when the person wakes up."
- Section 4.2: "We report the REMS analysis through a smartwatch for a person’s commercial use and with this we analyze this metric in such a way that we can do it at home and check it every day upon waking up."
- Section 3: "These vital sign measurements are performed using standard medical equipment."
- Informed Consent Statement: "Informed consent was obtained from all subjects involved in the study."

The only sentence about simulation ("Simulation results show that the proposed algorithm performs well in terms of network lifetime, packet delay and energy consumption.", Section 2.1) describes cited work. The article does not mention random numbers, a seed, or generated vital-sign values.

## Finding

```matlab
% Every claimed value of the 18 supplementary files (ijerph-20-05268-s001.zip).
% Each file is 100 consecutive draws of one MATLAB stream, in this order.
rng('default');          % MATLAB's default stream: Mersenne Twister, seed 5489
u = rand(1800, 1);       % u(k) is stream position k-1
HR_s   = round(55 + 49 * u(1:100));       % heart rate without the system, 55-104
HR_c   = round(62 + 32 * u(101:200));     % heart rate with the system, 62-94
BF_s   = round(13 + 8 * u(201:300));      % breathing frequency without, 13-21
BF_c   = round(12 + 6 * u(301:400));      % breathing frequency with, 12-18
T_s    = round(10 * (36.8 + 1.0 * u(401:500))) / 10;   % temperature without, 36.8-37.8
T_c    = round(10 * (36.5 + 0.7 * u(501:600))) / 10;   % temperature with, 36.5-37.2
OS_s   = round(89 + 10 * u(601:700));     % oxygen saturation without, 89-99
OS_c   = round(92 + 7 * u(701:800));      % oxygen saturation with, 92-99
TST_s  = round(5 + 2 * u(801:900));       % total sleep time without, 5-7
TST_c  = round(6 + 2 * u(901:1000));      % total sleep time with, 6-8
REMS_s = round(17 + 5 * u(1001:1100));    % REM sleep without, 17-22
REMS_c = round(20 + 5 * u(1101:1200));    % REM sleep with, 20-25
DS_s   = round(8 + 8 * u(1201:1300));     % deep sleep without, 8-16
DS_c   = round(10 + 10 * u(1301:1400));   % deep sleep with, 10-20
HRV_s  = round(15 - 10 * u(1401:1500));   % heart rate variability without, 15 down to 5
HRV_c  = round(20 - 10 * u(1501:1600));   % heart rate variability with, 20 down to 10
S_s    = round(4 + 8 * u(1601:1700));     % snoring without, 4-12
S_c    = round(2 + 8 * u(1701:1800));     % snoring with, 2-10
```

- **Distributions.** Every file is one uniform draw per value, scaled to a range and rounded to an integer (temperature to 0.1 °C). The "with" ranges are narrower or shifted from the "without" ones: heart rate 55-104 becomes 62-94, oxygen saturation 89-99 becomes 92-99, total sleep time 5-7 becomes 6-8 h.
- **Stream positions.** File *k* (0-based, in the order above) is draws 100*k* to 100*k* + 99. No draw is skipped or reused. The first three draws (0.8147, 0.9058, 0.1270) give heart rates 95, 99 and 61. The published file has 95, 99 and 68 (check 1).
- **Constants.** For each file, the integer `a` and `b` above (tenths for temperature) reproduce 83-95 values; no other integer pair reproduces more than 63 (check 2).
- **Derived values.** None: every claimed cell is one draw.
- The paper does not say these values were simulated or generated.

See "How to reproduce" for running and checking it.

## Published vs generated values

Generated values are rounded as printed; `*` marks a cell that does not reproduce. Values 1-3 and 100 of every file, in stream order. All cells: `compare.csv` (1,630 reproduced) and `not_reproduced.csv` (170). Table built by `readme_tables.py`.

<table>
<tr><th rowspan="2">file (.txt)</th><th rowspan="2">stream positions</th><th colspan="2">row 1</th><th colspan="2">row 2</th><th colspan="2">row 3</th><th colspan="2">row 100</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>HR_s</td><td>0-99</td><td>95</td><td>95</td><td>99</td><td>99</td><td>68*</td><td>61</td><td>72</td><td>72</td></tr>
<tr><td>HR_c</td><td>100-199</td><td>67</td><td>67</td><td>87</td><td>87</td><td>72</td><td>72</td><td>71*</td><td>87</td></tr>
<tr><td>BF_s</td><td>200-299</td><td>18</td><td>18</td><td>16</td><td>16</td><td>19</td><td>19</td><td>24*</td><td>17</td></tr>
<tr><td>BF_c</td><td>300-399</td><td>12</td><td>12</td><td>16</td><td>16</td><td>12</td><td>12</td><td>13</td><td>13</td></tr>
<tr><td>T_s</td><td>400-499</td><td>37.2</td><td>37.2</td><td>36.9</td><td>36.9</td><td>37.4</td><td>37.4</td><td>37.4</td><td>37.4</td></tr>
<tr><td>T_c</td><td>500-599</td><td>36.9</td><td>36.9</td><td>36.9</td><td>36.9</td><td>37.1</td><td>37.1</td><td>36.5</td><td>36.5</td></tr>
<tr><td>OS_s</td><td>600-699</td><td>98</td><td>98</td><td>95</td><td>95</td><td>98</td><td>98</td><td>92*</td><td>97</td></tr>
<tr><td>OS_c</td><td>700-799</td><td>96</td><td>96</td><td>98</td><td>98</td><td>94</td><td>94</td><td>99</td><td>99</td></tr>
<tr><td>TST_s</td><td>800-899</td><td>6</td><td>6</td><td>4*</td><td>5</td><td>6</td><td>6</td><td>6</td><td>6</td></tr>
<tr><td>TST_c</td><td>900-999</td><td>8</td><td>8</td><td>6</td><td>6</td><td>7</td><td>7</td><td>9*</td><td>8</td></tr>
<tr><td>REMS_s</td><td>1000-1099</td><td>22*</td><td>20</td><td>19</td><td>19</td><td>26*</td><td>22</td><td>22*</td><td>21</td></tr>
<tr><td>REMS_c</td><td>1100-1199</td><td>24</td><td>24</td><td>23</td><td>23</td><td>20</td><td>20</td><td>24</td><td>24</td></tr>
<tr><td>DS_s</td><td>1200-1299</td><td>12</td><td>12</td><td>22*</td><td>12</td><td>15</td><td>15</td><td>9</td><td>9</td></tr>
<tr><td>DS_c</td><td>1300-1399</td><td>14</td><td>14</td><td>17</td><td>17</td><td>19</td><td>19</td><td>16</td><td>16</td></tr>
<tr><td>HRV_s</td><td>1400-1499</td><td>16*</td><td>10</td><td>9</td><td>9</td><td>7</td><td>7</td><td>11</td><td>11</td></tr>
<tr><td>HRV_c</td><td>1500-1599</td><td>21*</td><td>19</td><td>17</td><td>17</td><td>19</td><td>19</td><td>22*</td><td>18</td></tr>
<tr><td>S_s</td><td>1600-1699</td><td>9</td><td>9</td><td>7</td><td>7</td><td>10</td><td>10</td><td>8*</td><td>5</td></tr>
<tr><td>S_c</td><td>1700-1799</td><td>9</td><td>9</td><td>7</td><td>7</td><td>10</td><td>10</td><td>0*</td><td>4</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **Stream layout.** The 18 files sit at draws 0, 100, 200 … 1700 of one stream, in the order of the Finding code (heart rate, breathing, temperature, oxygen, total sleep, REM, deep sleep, HRV, snoring; "without" before "with").
2. **Constants.** For every file, the next-best integer `a`, `b` reproduces 44-63 values, against 83-95 for the constants above.
3. **Rounding.** No generated value is within 0.0002 of a rounding boundary, so MATLAB's and NumPy's `round` give the same 1,800 values.
4. **Cells that do not reproduce (170).** 92 lie outside their recipe's range: all 10 in `S_c` are 0 (range 2-10); all 7 in `TST_c` are 9 (range 6-8); all 7 in `T_c` are 36.1 or 36.2 (range 36.5-37.2); `HR_c` has 102 and 103 (range 62-94). 20 of the 170 are in rows 98-100, against about 5 if spread evenly. 77 are higher than the generated value and 93 lower.
5. **Table 4** ("Metric Average without System" / "with System"). RR with the system, 14.59, equals the `BF_c` mean (14.59). The other five averages do not equal the file means: HR 73.51 / 69.88 against 81.14 / 75.82; RR without 16.90 against 16.78; T 37.33 / 36.84 against 37.32 / 36.81.
6. **Spearman correlations** (Section 4.2), from the published files: temperature-REM sleep without the system r = 0.221, p = 0.027; breathing-HRV r = 0.211, p = 0.035; temperature-REM sleep with the system r = −0.314, p = 0.001. All three equal the paper's values. Temperature-heart rate without the system gives r = −0.335, p = 0.001; the paper gives −0.331, p = 0.001. Total sleep time-snoring with the system gives r = −0.282 (the paper: "negative correlation between total sleep time and snoring with the use of the sensor network"). These five are the only pairs of the nine metrics with p < 0.05. From the generated (unaltered) values the same pairs give, in the same order, 0.209, 0.192 (p = 0.055), −0.223, −0.269 and −0.114 (p = 0.261): all five are weaker without the cells that do not reproduce.
7. **Tables 5 and 6** (Kolmogorov-Smirnov with estimated mean and SD, Lilliefors p by the Dallal-Wilkinson approximation): HR 0.021, RR 0.037, T 0.000, REMS 0.010 without the system; HR 0.002, RR 0.000, T 0.000 with it. All seven equal the paper's values. REMS with the system gives 0.000; the paper gives 0.010, the same as the row without.
8. **Figure 4** (heart rate box plots for men and women; no outliers drawn). From the image, its whiskers span 65-88 bpm without the system and 62-86 with it. The files `HR_s` and `HR_c` span 56-103 and 60-103; 54 and 24 of their 100 values lie outside those spans.
9. **Size.** Every file holds 100 values. Section 4.2 describes 50 people measured daily for 2 weeks in each condition.
10. **Earlier paper** (check 10; `earlier_2022_supplement.csv`). See the next section.

## Earlier paper by the same authors

The paper says its contribution is "to optimize the nature of the algorithm that the same authors have already implemented in previous works [58]". Ref. 58 is Del-Valle-Soto C., Nolazco-Flores J.A., Del Puerto-Flores J.A., Velázquez R., Valdivia L.J., Rosas-Caro J., Visconti P. "Statistical Study of User Perception of Smart Homes during Vital Signal Monitoring with an Energy-Saving Algorithm", *IJERPH* 19(16), 9966 (2022), [doi:10.3390/ijerph19169966](https://doi.org/10.3390/ijerph19169966). That paper says "We invited forty test subjects (20 women and 20 men) aged between 55 and 75 years old to participate in our research." Its supplementary archive (`ijerph-19-09966-s001.zip`, a RAR file despite its name) holds 8 files of 40 values: heart rate, breathing frequency, body temperature and "sleep rhythm", each `_sinsensores` and `_consensores`. All 320 values equal the same MATLAB stream, `round(a + b * rand)`, at draws 7120-7439 (40 per file: heart rate, breathing, temperature, sleep, each "without" first, the order used here): for example heart rate without sensors `round(70 + 52 * rand)` and with sensors `round(60 + 40 * rand)`. The two papers use different draws of the same stream.

## Figure 4

Figure 4 ("Heart rate with and without the monitoring system for men and women") plots heart rate by sex. The files have no sex column, so a point-by-point overlay is not possible. Check 8 compares the ranges.

## Not explained

- **170 cells** (`not_reproduced.csv`) differ from the generated value, with the patterns in check 4: runs of one value (0, 9, 36.1, 37.6, 99) and values outside the recipe's range. No other recipe was found for them. All five correlations the paper reports are stronger with these cells than without them (check 6).
- **Table 4.** Five of its six averages are not the file means (check 5). The changes in Section 4.2 follow from Table 4's numbers (RR 13.7%, HR 4.9%: "13%", "5%"), not from the files; T gives 1.3%, against "2%" in the text.
- **REMS with the system, Table 6** (p = 0.010) and the temperature-heart rate correlation (−0.331) are not obtained from the files (0.000; −0.335).
- **Figure 4.** It plots 65-88 bpm; the files hold values from 56 to 103 (check 8). Which values are men's and which women's is not in the files.
- **Draws 1800-7119**, between this paper's last file and the earlier paper's first, are in neither supplement.

## Open checks

- The earlier paper (ref. 58) needs its own review. Its statistics (Tables 9 and 10, paired t-tests) were not recomputed here.
- Figure 4's whisker ends were read off the raster image by eye (about ±0.5 bpm); a calibrated reading was not made.
- The deep sleep and heart rate variability results mentioned in Section 4.2 have no table, and were not checked beyond check 6.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-18). The screen matched `OS_c.txt` and `REMS_c.txt`; the other 16 files and the earlier paper were found from them. The replay kit (Generator details) keeps the screen's fitted maps: its REM block, `19.926 + 5.003 * rand` over draws 1100-1173, reproduces 61 of 69 values, while the round recipe `round(20 + 5 * rand)` over draws 1100-1199 reproduces 91 of 100 (`replay.py`).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## Related reproductions

- [Sensors-2025-PMC11946738-10.3390--s25061931-jamming-energy-recovery-times](https://github.com/Metascience-Observatory-Reproductions/Sensors-2025-PMC11946738-10.3390--s25061931-jamming-energy-recovery-times): Del-Valle-Soto C., Valdivia L.J., Velázquez R., Del-Puerto-Flores J.A., Varela-Aldás J., Visconti P. "Adaptive Jamming Mitigation for Clustered Energy-Efficient LoRa-BLE Hybrid Wireless Sensor Networks", *Sensors* 25(6), 1931 (2025). Shared authors: Carolina Del-Valle-Soto, Leonardo J. Valdivia, Paolo Visconti. Its supplementary archive also holds 18 text files built from MATLAB's default stream (`a + b * rand`, one file after another), with a small set of cells that do not reproduce.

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
| F1B1 | , column 'Oxygen' | `np.random.seed(5489)`, then `92 + 7 * np.random.random_sample(792)` | `rng('default')`, then `92 + 7 * rand(792, 1)` | 700–791 | 87 of 87 |
| F2B1 | , column 'REM' | `np.random.seed(5489)`, then `19.92610407252443 + 5.00313916474822 * np.random.random_sample(1174)` | `rng('default')`, then `19.92610407252443 + 5.00313916474822 * rand(1174, 1)` | 1100–1173 | 61 of 69 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | the paper, the values, the generating recipe, checks, what is not explained, status |
| `vital_signs_supplement.csv` | the 18 supplementary files, transcribed (column = file name) |
| `supplement_titles.csv` | the title line of each file |
| `earlier_2022_supplement.csv` | the 8 supplementary files of the earlier paper (ref. 58), transcribed |
| `transcribe_supplement.py` | makes the three CSV files above from the downloaded archives |
| `replay.py` | regenerates the values with NumPy and compares every cell; exits non-zero on any mismatch |
| `replay.m`, `mt19937_seed5489_state.txt` | the same recipe in MATLAB/GNU Octave (Octave loads the seed-5489 state) |
| `checks.py` | consistency checks: constants, ranges, the paper's statistics, Figure 4, the earlier paper |
| `readme_tables.py` | prints the "Published vs generated values" table |
| `compare.csv` | published value, generated value (the generator's exact output) and diff (published − generated) for the 1,630 reproduced cells, written by `replay.py` |
| `not_reproduced.csv` | the 170 cells that do not reproduce, with the generated value as printed, written by `replay.py` |
| `sources/` | downloaded article, figure and archives for local reference; not committed |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding). "This research received no external funding."
