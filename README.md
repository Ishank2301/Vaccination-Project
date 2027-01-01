<div align="center">

# Global Vaccination Analytics

**[Live Demo](https://ishank-coverage-explorer.vercel.app/) · [API health](https://ishank-coverage-explorer.vercel.app/api/health)**

The FastAPI explorer filters 84 displayed rows across the notebook’s seven saved SQL results. SQLite stores those excerpts only. No raw spreadsheets or live public health feeds are included. To rebuild with Python 3.11+, install `python -m pip install beautifulsoup4 -r explorer/requirements.txt`, then run `python explorer/prepare.py ../reports-release`. From that release directory run `python -m uvicorn main:app` or deploy it to Vercel. No environment variables are needed.


**[Notebook](https://ishank2301.github.io/Vaccination-Project/)**

The site renders the saved analysis with MkDocs Material and mkdocs-jupyter. Use Python 3.11 in a virtual environment, run `python -m pip install -r requirements.txt`, then `python -m mkdocs serve`. Verify with `python -m mkdocs build --strict`. Rendering requires no environment variables or spreadsheet downloads. Publish the contents of `site/` on `gh-pages` after building the default branch.


**Data Cleaning, Exploratory Data Analysis, SQL Database, and Power BI Dashboard for Global Vaccination Data**

An end-to-end public health analytics project that cleans and analyzes five WHO vaccination datasets spanning 194+ countries, 70 vaccine antigens, and 40+ years — uncovering regional coverage gaps, disease reduction trends, and dose drop-off patterns through 15 EDA charts, 7 SQL queries, and a 4-page interactive Power BI dashboard.

</div>

---

## Next-stage engineering plan

[Engineering roadmap](ROADMAP.md) · Planned work and release criteria

1. **Hardening.** Replace positional notebook extraction with validated report identifiers and test missing or truncated outputs.
2. **Infrastructure and CI/CD.** Align the Pages workflow with the default branch and build a separate tested SQLite release for Vercel.
3. **Observability and benchmarks.** Track report availability, source freshness and filter accuracy against saved outputs.
4. **Feature expansion.** Add source context, comparison filters and reproducible exports of displayed rows.

## Overview

This project analyzes a multi-table WHO vaccination dataset spanning 5 relational Excel tables, 194+ countries, and records from 1940 to 2023 to achieve four primary objectives:

1. **Clean and validate** five raw WHO datasets covering vaccination coverage, disease incidence rates, reported cases, vaccine introduction status, and vaccine schedules.
2. **Explore and visualize** global vaccination trends, regional disparities, dose drop-off rates, and coverage-incidence correlations through 15 professional charts.
3. **Build a normalized SQL database** with 7 analytical queries answering real public health business questions around resource allocation, disease reduction, and vaccine introduction gaps.
4. **Deliver interactive Power BI dashboards** connected to the SQL database through 4 themed pages covering coverage overview, disease trends, vaccine program analysis, and KPI monitoring.

---

## Data Pipeline

The raw dataset spans 5 relational Excel tables. The Coverage table (399,859 rows) is the analytical core; all other tables provide disease, introduction, and schedule context joined on ISO country codes.

| Step | Action |
|------|--------|
| 1 | Loaded all 5 Excel tables: Coverage, Incidence Rate, Reported Cases, Vaccine Introduction, Vaccine Schedule |
| 2 | Filtered all tables to `GROUP == 'COUNTRIES'` to remove regional and global aggregate rows |
| 3 | Dropped rows with nulls in critical identifier columns (CODE, NAME, YEAR, ANTIGEN/DISEASE) |
| 4 | Converted `YEAR` from float64 to integer via `astype(int)` for SQL JOIN and sort compatibility |
| 5 | Stripped leading/trailing whitespace from all string columns to prevent join failures |
| 6 | Capped `COVERAGE` at 100% via `clip(upper=100)` to correct administrative overcounting artifacts |
| 7 | Dropped rows where `COVERAGE` is null — the primary analysis metric requires non-null values |
| 8 | Removed rows where `CASES < 0` — negative case counts are data entry errors |
| 9 | Standardized `INTRO` column to only 'Yes' or 'No' values in the Introduction table |
| 10 | Filled null `GEOAREA` with 'UNKNOWN' in the Schedule table to prevent SQL GROUP BY null propagation |

**Records after cleaning:**

| Table | Original | Cleaned | Removed |
|-------|----------|---------|---------|
| Coverage Data | 399,859 | 230,477 | 169,382 |
| Incidence Rate Data | 84,946 | 61,584 | 23,362 |
| Reported Cases Data | 84,870 | 65,470 | 19,400 |
| Vaccine Introduction | 138,321 | 138,320 | 1 |
| Vaccine Schedule | 8,053 | 8,052 | 1 |

---

## SQL-Based Exploration

Seven production-style analytical queries were run via Python's built-in `sqlite3` module on a normalized SQLite database (`vaccination.db`) loaded from all five cleaned DataFrames:

| Query | Business Question Answered |
|-------|---------------------------|
| Q1 | Average vaccination coverage by WHO region (2010–2023) |
| Q2 | Countries with below 50% coverage for priority vaccines (BCG, DTP3, MCV1, POL3, HepB3) |
| Q3 | Global disease cases trend by year — tracking impact of vaccination over time |
| Q4 | Disease case reduction pre-vs-post 2000 (CTE-based percentage reduction calculation) |
| Q5 | Vaccine introduction rate by WHO region — identifying introduction disparities |
| Q6 | DTP dose drop-off coverage by WHO region (DTPCV1 vs DTPCV3 comparison) |
| Q7 | Countries with highest average disease incidence rates — outbreak response targeting |

---

## Exploratory Data Analysis

15 charts were produced across three levels of analysis covering all major project business questions.

### Univariate Analysis

| Chart | Visual | Insight |
|-------|--------|---------|
| Chart 1 | Top 10 Countries by Average Vaccination Coverage | European and Caribbean nations lead with 95%+ average coverage |
| Chart 2 | Distribution of Vaccination Coverage (%) | Bimodal distribution — peak at 90–100% with a secondary mass at 0–30% |
| Chart 3 | Top 10 Diseases by Total Reported Cases | Pertussis and Measles dominate global case burden historically |
| Chart 4 | Distribution of Disease Incidence Rates | Extremely right-skewed — majority near zero, confirming broad vaccination success |
| Chart 5 | Vaccine Introductions by WHO Region | EURO and AMRO lead in total introductions; AFRO has fewest despite highest burden |

### Bivariate Analysis

| Chart | Visual | Insight |
|-------|--------|---------|
| Chart 6 | Vaccination Coverage vs Disease Incidence (Scatter + Pearson r) | Clear negative correlation — higher coverage leads to lower incidence rates |
| Chart 7 | Total Global Disease Cases Trend Over Years | Consistent downward trajectory from 1980s onward following EPI expansion |
| Chart 8 | Vaccination Coverage Trend by WHO Region Over Years | EURO/AMRO lead throughout; AFRO shows gradual improvement from 2000s |
| Chart 9 | Top Diseases with Greatest Case Reduction (Pre vs Post 2000) | Poliomyelitis and Diphtheria show greatest reductions post-vaccination scaling |
| Chart 10 | Vaccine Dose Drop-off — DTPCV1 vs DTPCV3 | Measurable percentage-point drop between 1st and 3rd DTP doses globally |

### Multivariate Analysis

| Chart | Visual | Insight |
|-------|--------|---------|
| Chart 11 | Correlation Heatmap — Coverage, Incidence Rate, Cases | Coverage negatively correlated with both incidence rate and total cases |
| Chart 12 | Priority Vaccine Coverage by WHO Region (Heatmap) | AFRO critically low on DTPCV3 and HEPB3; EURO achieves 90%+ across all antigens |
| Chart 13 | High Incidence Despite High Coverage (Scatter Quadrant) | Identifies outlier countries where coverage does not translate to disease protection |
| Chart 14 | Coverage Trend for Priority Antigens Over Years (Multi-line) | BCG maintains highest baseline; MCV1 approaching but not reaching 95% WHO threshold |
| Chart 15 | Bottom 10 Countries by Average Vaccination Coverage | AFRO and EMRO dominate — direct input for resource allocation prioritization |

---

## Power BI Dashboard

Four interactive dashboard pages were built in Power BI Desktop, connected to `vaccination.db` via the SQLite ODBC driver.

| Page | Visuals |
|------|---------|
| **Coverage Overview** | Geographical map (coverage by country), Bar chart (coverage by WHO region), Year slicer, Antigen slicer |
| **Disease Trends** | Line chart (global cases over time), Bar chart (top diseases by cases), Scatter plot (coverage vs incidence rate), Disease slicer |
| **Vaccine Program Analysis** | Bar chart (DTP dose drop-off DTPCV1 vs DTPCV3), Line chart (priority antigen coverage trends), Matrix heatmap (coverage by WHO region and antigen), Bar chart (bottom countries by coverage) |
| **KPI Dashboard** | Cards (global average coverage, total reported cases), Gauge (coverage vs 95% WHO target), Table (highest incidence rate countries) |

---

## Key Findings

- **Negative correlation confirmed** — higher vaccination coverage directly leads to lower disease incidence rates at the country-year level, validating the core epidemiological justification for vaccination programs.

- **AFRO region is the highest-priority target** for resource allocation — it consistently shows the lowest average coverage across all priority vaccines (BCG, DTP3, MCV1, POL3, HepB3) across all time periods.

- **DTP dose drop-off is a measurable global challenge** — a percentage-point gap exists between DTPCV1 (1st dose) and DTPCV3 (3rd dose) globally, with AFRO showing the largest absolute gap, confirming that dose completion is the key operational bottleneck.

- **Poliomyelitis and Diphtheria show the greatest post-2000 case reductions**, directly attributable to sustained WHO EPI vaccination programs — demonstrating the long-term compounding return on investment in immunization.

- **BCG achieves the highest coverage globally** because it is administered at birth alongside maternity care, making it logistically simpler to maintain high coverage without separate follow-up visits.

- **Measles (MCV1) remains the highest resurgence risk** — global average coverage has not yet reached the 95% herd immunity threshold required to prevent outbreak transmission.

---

## Repository Structure

- `docs/Global_Vaccination_Analytics.ipynb` contains the code and saved query outputs.
- `docs/index.md`, `mkdocs.yml` and the root `requirements.txt` support the documentation site.
- `explorer/prepare.py` builds `reports.db` for the read-only API in `explorer/main.py`.
- The five workbooks, Power BI file and generated notebook outputs on disk are external to this checkout.

The existing `.github/workflows/deploy-docs.yml` listens for pushes to `main` and `master`. The current default branch is `jules-mkdocs-site-generation-15976617496372327222`. Until the trigger changes, verify the documentation with `python -m mkdocs build --strict` and publish intentionally.

---

## Business Recommendations

**Resource Allocation —** Prioritize the countries identified in SQL Query 2 with below 50% average coverage for priority vaccines. Focus investment on cold chain infrastructure, health worker training, and community outreach in AFRO and EMRO regions.

**Disease Prevention —** Scale and maintain Measles (MCV1) coverage globally to reach the 95% herd immunity threshold. Measles is the most at-risk vaccine-preventable disease for resurgence given persistent coverage gaps.

**Dose Completion —** Implement active follow-up mechanisms (SMS reminders, community health worker home visits) for DTPCV3, POL3, and HEPB3 in AFRO and EMRO to close the measurable dose drop-off gap between first and third vaccination visits.

**Global Health Policy —** The vaccine introduction disparity between EURO/AMRO and AFRO/EMRO should directly inform GAVI funding priorities, particularly for newer vaccines (Rotavirus, PCV, HPV) widely adopted in high-income regions but absent from many low-income country schedules.

---

## Running the Project

### Python notebook

Run the following from a fresh Python environment.

```bash
git clone https://github.com/Ishank2301/Vaccination-Project.git
cd Vaccination-Project
python -m pip install -r requirements.txt notebook
cd docs
python -m jupyter notebook Global_Vaccination_Analytics.ipynb
```

For re-execution, place authorized copies of `coverage-data.xlsx`, `incidence-rate-data.xlsx`, `reported-cases-data.xlsx`, `vaccine-introduction-data.xlsx` and `vaccine-schedule-data.xlsx` in `docs/data/`. The notebook expects `BASE_PATH = "data/"` relative to the kernel working directory. Check that the kernel runs from `docs/` before executing any cells. Saved results can be viewed without those files.

### Power BI dashboard

The analysis describes a separate desktop report. To recreate it, run the notebook’s SQL export first. Point an approved SQLite connection at `docs/database/vaccination.db`, verify each table’s grain and join keys, and recreate the visualizations in Power BI Desktop. A prebuilt `.pbix` file is not included.

---

## Tech Stack

| Tool | Version | Purpose |
|------|---------|---------|
| Python | 3.10+ | Data processing, EDA, and SQL database creation |
| pandas | 3.0.2 | DataFrame operations, groupby, merge, read_excel |
| numpy | 2.4.4 | Numerical operations and quantile calculations |
| matplotlib | 3.10.8 | All 15 static chart generations |
| seaborn | 0.13.2 | Heatmaps and correlation visualizations |
| openpyxl | 3.1.5 | Reading .xlsx dataset files |
| sqlite3 | Built-in | SQL database creation and 7 analytical queries |
| Power BI Desktop | Latest | 4-page interactive dashboard |
| SQLite ODBC Driver | Latest | Connecting Power BI to vaccination.db |

---

## Author

**Ishank — AI/ML Engineer**

[![LinkedIn](https://img.shields.io/badge/LinkedIn-0077B5?style=flat-square&logo=linkedin&logoColor=white)](https://linkedin.com/in/Ishank2301)
[![GitHub](https://img.shields.io/badge/GitHub-121011?style=flat-square&logo=github&logoColor=white)](https://github.com/Ishank2301)
[![Kaggle](https://img.shields.io/badge/Kaggle-20BEFF?style=flat-square&logo=kaggle&logoColor=white)](https://www.kaggle.com/Ishank2301)
[![LeetCode](https://img.shields.io/badge/LeetCode-181717?style=flat-square&logo=leetcode&logoColor=FFA116)](https://leetcode.com/u/Ishank2301/)
[![Email](https://img.shields.io/badge/Email-D14836?style=flat-square&logo=gmail&logoColor=white)](mailto:ishankmishra579@gmail.com)


---

<div align="center">

*If this project was useful, a ⭐ on the repository is appreciated.*

</div>

## Container and delivery

Run `python explorer/prepare.py ../release` to package the seven saved tables. SQLite stores the notebook SHA-256 revision alongside its rows in the source table. The runtime mounts the complete filesystem read-only. GitHub Pages publishes the documentation independently after the strict build succeeds.

Run `docker compose up --build --wait api` then `python check_release.py http://127.0.0.1:8000`. Set `APP_PORT` to change the loopback port. The API runs as UID 10001 with a read-only filesystem. `docker compose down` keeps named volumes.

The Verified delivery workflow runs checks on pull requests and the default branch. Only the allowlisted release is archived. To enable the gated deployment job, configure repository variables `VERCEL_PROJECT_ID` and `VERCEL_ORG_ID` and the production environment secret `VERCEL_TOKEN`. Leave them unset for CLI releases. Never put provider credentials in the image or build artifact.

Use the workflow's downloaded release directory for CLI deployment. Run `vercel deploy` there, verify the preview and deploy the same files with `vercel deploy --prod` to use production settings. For rollback, select the previous verified production deployment in Vercel and restore the entire release. Do not mix assets across versions.
