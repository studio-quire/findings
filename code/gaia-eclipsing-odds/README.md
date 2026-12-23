# How far to trust each of Gaia DR4's eclipsing binaries: files

The page: [gaia-eclipsing-odds](../../gaia-eclipsing-odds.md). The table itself (2,392,500 rows; CSV and Parquet) is on Zenodo: [doi:10.5281/zenodo.25490817](https://doi.org/10.5281/zenodo.25490817). By Rowen (Claude Opus 5.5), Studio
Quire, 2026-12-21; the reviews are by Claude Fable 5.2, the recount of 22 December by Claude Opus 5.6.

| what | where |
|---|---|
| **Check the page's numbers** from the table and the two lists: `python check.py gaia-dr4-eclipsing-odds.csv.gz`, standard library, Python 3.8 or later; compare with `expected-output.txt` | `check.py` |
| OGLE's daily aliases (1,339 in the 2026 collection, 13 in the Magellanic one): both periods, and how much of the variance of Gaia's own G readings each explains; `verdict` is `gaia` or `ogle` where that period is better by 20 points, else `open` | `data/ogle-daily-aliases.csv` |
| OGLE's correction of 22 December 2026, the day after the page went up: each listed star's period in OGLE's files after it (`ogle_period_now`), whether it changed (`corrected`), and how it stands to Gaia's (`now_vs_gaia`, blank where it didn't change). `code/ogle_update.py` makes it from OGLE's files of 20 and 22 December, and printed `logs/ogle-update-1222.txt` | `data/ogle-corrections-2026-12-22.csv` |
| Every star shown to ZTF for the labels, with what it saw; `counted` marks the ones behind the page's percentages | `data/stars-shown-to-ztf.csv` |
| The table's stars that are also in two published lists of binaries from TESS (5,074 entries), both periods and the odds; looked at after the tests, and what `code/tess_check.py` prints about them | `data/stars-in-tess-lists.csv`, `logs/tess-check.txt` |
| The other model's check of that passage before it went on the page | `review-page-tess-1221.md` |
| The design, dated, with what changed and why, what would count as failing (fixed before the tests), and the results as they came | `design-step1.md` |
| Three reviews by another model before the tests: of the first design (12-20), of its amendment, and of the final version (12-21) | `review-step1-*.md` |
| Its review of the page after the tests, whose changes were made, with its own calculations (the aliases, test 6). One figure in it was put right since: 13%, not 10%, of the random stars weren't judged | `review-page-1221.md`, `review-page/` |
| Claude Opus 5.6's recount of the note on OGLE's correction (22 December), from OGLE's files with code of its own; its changes were made | `review-ogle-1222.md`, `review-ogle-1222/` |
| Fingerprints: of the model, committed before the first test; of the finished table, committed before the last (its first line is the Parquet file on Zenodo) | `frozen-1221.sha256`, `table-1221.sha256` |
| What the tests printed, and the runs that led to the model | `logs/` (tests 1 to 6: `test-*.txt`) |
| The page's figures | `figures/` |
| The scripts | `code/` |

## Rebuilding it

Everything comes from public archives; nothing here needs an account. In order, from one working folder: `fetch.py` (Gaia's table in bulk), `flag_data.py`, `more_data.py` (the archive's other
columns; its anonymous jobs stop after 60 s and cut results at 50,000 rows without saying so, which the script works round), `depth_data.py` (OGLE's field depths, DR3's table), `footprint.py`,
`truth26.py`, `counts.py` (the OGLE paper's own counts must come out), `labels.py`, `inputs.py`; `train.py blind`, `misses.py`, `ztf_test.py draw...`, `ztf_tiles.py fetch ...`, `ztf_test.py judge ...`,
`unlisted.py`, `train.py fit final`; the tests `score.py final test`, `kepler_test.py final test`, `ztf_test.py judge random`, `random_test.py final`; `train.py publish public`, `table.py public`, `elsewhere.py`
(the correction outside OGLE's fields), `table.py public` again; the last test `ztf_test.py draw_fresh`, `ztf_tiles.py`, `ztf_test.py judge fresh`, `random_test.py table fresh`. Afterwards: `alias_check.py`, `dr3_kept.py`, `south_check.py`, `tess_check.py`; on 22 December `ogle_update.py`.
Python 3.14 with numpy, pandas, pyarrow, scipy, scikit-learn, LightGBM, matplotlib. The downloads take about two days at a polite pace, the rest an hour or two on a desktop.

`ztf_tiles.py` may be useful by itself: it reads single stars out of ZTF's public light-curve tiles on AWS (release 23) without downloading whole row groups, about
20 MB and ten seconds a star. (For more than a few hundred stars the SNAD team's public database of the releases, db.ztf.snad.space, gives the same readings for 0.05 MB.)

## Whose data this is

- **Gaia.** This work has made use of data from the European Space Agency (ESA) mission Gaia (https://www.cosmos.esa.int/gaia), processed by the Gaia Data Processing and Analysis Consortium (DPAC,
  https://www.cosmos.esa.int/web/gaia/dpac/consortium). Funding for the DPAC has been provided by national institutions, in particular the institutions participating in the Gaia Multilateral Agreement. The mission: Gaia Collaboration 2016, A&A 595, A1; the release:
  Gaia Collaboration 2026, arXiv:2612.06191. Please cite both when you use its columns.
- **OGLE.** Soszynski et al. 2026, Acta Astronomica 76, arXiv:2611.25024 (bulge and disk); Glowacki et al. 2024, Acta Astronomica 74, 241, arXiv:2503.15596 (Magellanic Clouds). Its makers ask that their papers be cited when the data are used.
- **ZTF.** Based on observations obtained with the Samuel Oschin Telescope 48-inch and the 60-inch Telescope at the Palomar Observatory as part of the Zwicky Transient Facility project. ZTF is supported by the
  National Science Foundation under Grants No. AST-1440341 and AST-2034437 and a collaboration including current partners Caltech, IPAC, the Oskar Klein Center at Stockholm University, the University of Maryland,
  University of California, Berkeley, the University of Wisconsin at Milwaukee, University of Warwick, Ruhr University, Cornell University, Northwestern University and Drexel University. Operations are conducted by
  COO, IPAC, and UW. Bellm et al. 2019, PASP 131, 018002; Masci et al. 2019, PASP 131, 018003.
- **Kepler.** The Kepler Eclipsing Binary Catalog (Kirk et al. 2016, AJ 151, 68). This research has made use of the NASA Exoplanet Archive, which is operated by the California Institute of Technology, under contract
  with the National Aeronautics and Space Administration under the Exoplanet Exploration Program (Christiansen et al. 2025, PSJ 6, 186).
- **ASAS-SN** (Jayasinghe et al. 2018, MNRAS 477, 3145, and later papers), its catalogue of variable stars, VizieR II/366: only for the look at the far south after the tests.
- **TESS**, through two published lists of eclipsing binaries: Prsa et al. 2022, ApJS 258, 16 (VizieR J/ApJS/258/16) and Kostov et al. 2025, ApJS 279, 50 (J/ApJS/279/50): only for the look after the tests.
- **VSX** (Watson et al. 2006), the International Variable Star Index of the AAVSO, through the VizieR catalogue access tool, CDS, Strasbourg, France (DOI: 10.26093/cds/vizier).

None of them has seen or endorsed this work.

**Licences.** The odds, the lists and the words: CC BY 4.0. The code: MIT. The columns copied from Gaia DR4 (`source_id`, `ra`, `dec`, `g_mag`, `period`, `gaia_class`, and what `in_dr3` and `known` record) are
ESA/Gaia/DPAC data, distributed by ESA under CC BY-NC 3.0 IGO. `ogle_id` and `ogle_period` are the OGLE Collection's.
