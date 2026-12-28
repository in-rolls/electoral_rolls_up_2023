## Uttar Pradesh Electoral Rolls 2023

[![Data: Dataverse](https://img.shields.io/badge/data-10.7910%2FDVN%2FOG47IV-blue)](https://doi.org/10.7910/DVN/OG47IV)
[![License: MIT](https://img.shields.io/badge/code-MIT-green)](LICENSE)

The February 2023 index contains 161,203 polling-station parts across 403 assembly constituencies and 75 districts. Each row gives the link recorded for a part on the [Uttar Pradesh Chief Electoral Officer's portal](https://ceouttarpradesh.nic.in/rollpdf/rollpdf.aspx). The index counts links. It cannot establish whether the portal listed more parts or whether every PDF was saved. The PDFs themselves are in the [Indian Electoral Roll PDF Corpus](https://github.com/in-rolls/electoral_rolls) on Harvard Dataverse at [doi:10.7910/DVN/OG47IV](https://doi.org/10.7910/DVN/OG47IV); because the rolls carry personal information, access is restricted to research use.

### Data

| File | Where | What |
|---|---|---|
| `data/up-2023-electoral-rolls.csv` | this repository | 161,203 rows, one per part: district, constituency, part number, polling station, and the portal link to its PDF |
| `up-electral-roll-001.7z` ... `up-electral-roll-323.7z` | Dataverse, restricted | the collection notes report 323 archives totaling 627 GiB, uploaded March 2024 |

The archive names carry a typo (`electral`) from upload; they are kept as published so existing references still resolve. File sizes alone cannot tell you whether each archive can be extracted independently. The collection script names the files `<District>_<AC_Number>_<Part_Number>.pdf`. Use the district on each row when matching files to the CSV.

**Columns** of `data/up-2023-electoral-rolls.csv`:

| Column | Notes |
|---|---|
| `District` | District name as in the portal's dropdown, e.g. `Agra`. 75 values. |
| `AC_Name` | Assembly constituency name as in the dropdown, e.g. `Agra Cantt.`. 31,080 rows (19.28%) have a trailing space. Strip it before matching. |
| `AC_Number` | Assembly constituency number, 1--403. |
| `Part_Number` | Part (polling-station roll) number within the constituency, 1--1,121. `(AC_Number, Part_Number)` is unique. |
| `Polling_Station_Name` | Polling station name in Hindi, e.g. `कलैक्ट्रेट कचहरी नई इमारत क.नं. 1`. |
| `ElectorRollPdf` | Portal URL of the CAPTCHA page that serves the PDF, e.g. `https://ceouttarpradesh.nic.in/rollpdf/PopupCaptcha.aspx?link=...`. Each link is gated by a CAPTCHA and may no longer resolve. |

Four constituencies have parts listed under two districts (AC 30: Moradabad/Sambhal; 58: Ghaziabad/Hapur; 184: Amethi/Sultanpur; 271: Ayodhya/Barabanki), so `AC_Number` does not nest cleanly inside `District`.

### How the data were collected

The scrape ran in two steps, in February--March 2023:

1. [`01-up-scrape-pdf-links.ipynb`](01-up-scrape-pdf-links.ipynb) walks the portal's ASP.NET form: for each district it posts back to list the constituencies, for each constituency it posts `Show`, then pages through the results grid (`Page$N` postbacks), recording one row per part. Duplicate rows are dropped and the result written to `data/up-2023-electoral-rolls.csv`.
2. [`02-download_pdf.py`](02-download_pdf.py) requested the files and skipped existing paths. The original check could accept an HTML error page or skip an incomplete file after a restart. The number of affected files, if any, is unknown. The script now requires a 200 response and a readable PDF page tree with at least one page. It writes a temporary file before replacing the destination. An unreadable existing file stops processing and stays in place.

The collection scripts document the 2023 portal, which has since changed.

### Check an extracted copy

Run the following locally on the directory containing the extracted PDFs. No portal connection or access credentials are needed for the check.

```bash
python -m pip install pypdf
python roll_files.py /path/to/extracted
```

The check compares file names across subdirectories with the index and counts missing names, unexpected names, duplicate copies and unreadable files. It fails if any count is positive. A readable PDF under the expected name could still contain the wrong part. The check neither extracts voter records nor verifies the contents of individual pages.

### Getting the PDFs

Request access through the procedure described in [in-rolls/electoral_rolls](https://github.com/in-rolls/electoral_rolls#how-do-i-get-the-electoral-roll-pdfs) (a form plus IRB approval), then download from [Dataverse](https://doi.org/10.7910/DVN/OG47IV).

### Citation

See [CITATION.cff](CITATION.cff). Please cite the Dataverse DOI for the data.

### License

Code is MIT. The rolls are published by the Chief Electoral Officer, Uttar Pradesh; the Dataverse copy is restricted to research use.

<!-- adjacent:start -->

## 🔗 Adjacent Repositories

- [in-rolls/electoral_rolls_bihar_2020](https://github.com/in-rolls/electoral_rolls_bihar_2020) — Bihar Electoral Rolls 2020
- [in-rolls/electoral_rolls](https://github.com/in-rolls/electoral_rolls) — PDFs of Indian Electoral Rolls
- [in-rolls/electoral_rolls_elector_count](https://github.com/in-rolls/electoral_rolls_elector_count) — Estimate the total number of electors in a state by counting the number of pages in all the electoral rolls
- [in-rolls/polling_stations_up](https://github.com/in-rolls/polling_stations_up) — UP Polling Center Locations
- [in-rolls/electoral_rolls_parse_searchable](https://github.com/in-rolls/electoral_rolls_parse_searchable) — Parse Searchable Electoral Rolls

_Powered by [Adjacent](https://github.com/gojiplus/adjacent)_

<!-- adjacent:end -->
