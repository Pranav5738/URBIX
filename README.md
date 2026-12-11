# URBIX

## Urban Mobility & EV Infrastructure Intelligence

URBIX is an end-to-end analytics portfolio project exploring New York City taxi trips and municipal electric-vehicle (EV) charging activity. Python notebooks turn trip and session records into business KPIs, temporal and location-based summaries, and Power BI-ready datasets; a Power BI report brings the findings together for operational and executive review.

The analysis focuses on descriptive evidence: how taxi activity and revenue differ between January 2024 and January 2025, when and where trips are concentrated, and how charging sessions and energy delivery vary across stations. These results describe the available datasets; they do not establish causes or forecast future demand.

**Repository:** [Pranav5738/URBIX](https://github.com/Pranav5738/URBIX) · **Author:** [@Pranav5738](https://github.com/Pranav5738)

## Technology

[![Python](https://img.shields.io/badge/Python-Analysis-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Jupyter](https://img.shields.io/badge/Jupyter-Notebooks-F37626?logo=jupyter&logoColor=white)](https://jupyter.org/)
[![Power BI](https://img.shields.io/badge/Power%20BI-Report-F2C811?logo=powerbi&logoColor=black)](https://powerbi.microsoft.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Prototype%20ingestion-4169E1?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Neon](https://img.shields.io/badge/Neon-PostgreSQL%20connection-00E599?logo=neon&logoColor=black)](https://neon.tech/)

Python analysis uses Pandas, NumPy, Matplotlib, and Seaborn. Excel workbooks are read as analysis inputs. PostgreSQL/Neon support is limited to connection and taxi staging code; a completed end-to-end database ingestion is **not** verified. No machine-learning model or production deployment is part of the current project.

## Dashboard Preview

The Power BI report file is available at [`URBIX Report.pbix`](./URBIX%20Report.pbix). It contains three report pages. Dashboard image previews are not currently present in the repository; add exported screenshots at the paths below to display them here.

| Report page | Screenshot to add |
|---|---|
| Taxi Business Intelligence | `assets/dashboards/taxi-business-intelligence.png` |
| EV Charging Intelligence | `assets/dashboards/ev-charging-intelligence.png` |
| Executive Overview | `assets/dashboards/executive-overview.png` |

## Project Overview

Urban mobility and public charging infrastructure create operational questions that are difficult to answer from raw trip and session logs alone. URBIX prepares and summarizes those records into measures that can be compared by month, hour, borough, charging station, and session status.

The taxi comparison is limited to **January 2024 versus January 2025**. The EV analysis uses the available NYC municipal-lot and garage charging dataset snapshot. This is a descriptive analytics project: it does not estimate causal effects, forecast demand, or assess the full NYC transportation system.

## Business Problem

Taxi operators and city stakeholders need to understand trip volume, revenue, pickup concentration, and time-of-day demand. EV infrastructure stakeholders need visibility into charging throughput, energy delivery, station-level performance, and charging session outcomes. The project organizes both datasets into readable KPIs and dashboards so that patterns and potential areas for further investigation can be identified.

## Project Objectives

- Compare taxi activity and selected business KPIs across two January reporting periods.
- Examine taxi demand by hour, weekday, borough, and pickup/drop-off zone.
- Summarize total charging sessions, energy delivery, session duration, and station performance.
- Inspect session status and available invalidity information rather than treating every record as equivalent.
- Produce compact analysis outputs suitable for Power BI.
- Document data and implementation limitations so descriptive findings are not overstated.

## Dataset Sources and Descriptions

| Dataset | Source and period | Use in URBIX |
|---|---|---|
| NYC Yellow Taxi Trip Records | [NYC TLC trip record data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page); January 2024 and January 2025 Parquet files | Trip counts, total-amount revenue, average fare, trip distance, passenger count, duration, temporal demand, borough and zone analysis |
| NYC Taxi Zone Lookup | TLC zone lookup CSV in `data/external/` | Maps pickup/drop-off location IDs to zone and borough labels |
| EV Charging Data — Municipal Lots and Garages | [NYC Open Data dataset `kj7g-u4gp`](https://data.cityofnewyork.us/Transportation/Electric-Vehicle-EV-Charging-Data-Municipal-Lots-a/kj7g-u4gp) | Session counts and status, energy delivered, charging duration, station performance, and date-based demand summaries |

The EV workbook snapshot analyzed in the notebooks contains **114,960 rows and 15 columns**. Its fields include station and location identifiers, date, charge duration, energy provided, session status, and invalidity reason. NYC Open Data can be updated; results may differ when the source is refreshed. The published fields do not provide latitude/longitude coordinates, so the current analysis is not a precise geographic map of charger locations.

Source datasets and generated exports under `data/raw/` and `data/processed/` are excluded by the repository's `.gitignore` (except `.gitkeep` files). The current local copies may therefore not be available to someone cloning the GitHub repository. See [Limitations](#limitations) before attempting to reproduce the results.

## Technology Stack

| Tool | How it is used |
|---|---|
| Python | Notebook analysis and taxi staging/connection utilities |
| Pandas, NumPy | Tabular data preparation, aggregation, and KPI calculations |
| Matplotlib, Seaborn | Exploratory plots and analytical visualizations |
| Jupyter Notebook | Exploratory data analysis and business analysis workflow |
| Power BI | Three-page report built from taxi and EV summaries |
| Excel / Parquet / CSV | Source workbooks, trip data, lookup data, and analysis exports |
| PostgreSQL / Neon | Prototype database connection and taxi staging loader; successful ingestion is not established |
| Git / GitHub | Source control and project hosting |

`requirements.txt` currently lists only the PostgreSQL client and dotenv dependencies. It is not a complete lockfile for the analysis notebooks.

## Repository Architecture

```text
URBIX/
├── README.md
├── URBIX Report.pbix                 # Power BI report (three pages)
├── requirements.txt                  # Database connection dependencies
├── data/
│   ├── external/
│   │   └── taxi_zone_lookup.csv
│   ├── raw/                          # Local source data; ignored by Git
│   │   ├── yellow_tripdata_2025-01.parquet
│   │   └── yellow_tripdata_2026-01.parquet
│   └── processed/                    # Local prepared data and Power BI exports; ignored by Git
│       ├── Electric_Vehicle_(EV)_Charging_Data_-_Municipal_Lots_and_Garages_20261208.csv.xlsx
│       ├── nyc_yellow_taxi_combined.parquet
│       └── powerbi/
│           ├── borough_demand.csv
│           ├── ev_station_performance.csv
│           ├── hourly_demand.csv
│           └── taxi_kpis.csv
├── notebooks/
│   ├── 01_ev_charging_eda.ipynb
│   ├── 02_nyc_taxi_eda.ipynb
│   ├── 03_taxi_business_analysis.ipynb
│   ├── 04_ev_charging_business_analysis.ipynb
│   ├── yellow_tripdata_2024-01.parquet
│   └── yellow_tripdata_2025-01.parquet
├── src/
│   ├── ingestion/
│   │   ├── load_taxi_data.ipynb
│   │   └── taxi_staging.py
│   └── utils/
│       └── database.py
├── tests/
│   ├── test_neon_connection.py
│   └── test_taxi_staging.py
├── dashboard/                        # No dashboard screenshots currently included
├── docs/
├── models/                            # No model implementation currently included
├── reports/
└── sql/                               # Analysis/schema/transformation folders are placeholders
```

The `data/processed/powerbi/` entries above describe generated local files. They are ignored by Git and may not exist in a clean clone. Several analysis notebooks and the staging utility are present in the current workspace but may need to be added to version control separately.

## Project Workflow

```mermaid
flowchart LR
    A[NYC TLC trip Parquet] --> B[Taxi EDA and validation]
    C[Taxi zone lookup] --> B
    D[NYC Open Data EV workbook] --> E[EV EDA and KPI analysis]
    B --> F[Taxi KPI and demand CSVs]
    E --> G[EV station performance CSV]
    F --> H[Power BI report]
    G --> H
    H --> I[Taxi, EV, and executive pages]
    B -. optional prototype .-> J[PostgreSQL staging loader]
```

The two analysis streams are kept distinct until their summaries are combined in the executive report. The optional PostgreSQL path is a prototype and is not required to reproduce the notebook-based analysis.

## Data Cleaning and Preprocessing

The notebooks inspect taxi data for duplicate rows and invalid pickup/drop-off timestamps, derive time features, and join taxi location IDs to the zone lookup. Missing borough labels are represented as `Unknown` in the relevant lookup preparation. The analysis then aggregates trips and sums the `total_amount` field for the revenue KPI; average fare is calculated from `fare_amount`.

For EV records, the notebooks convert energy and charge-duration columns to numeric values and inspect session status and invalidity information. The analysis groups sessions by station and status and derives date-based weekday summaries. These steps do not constitute a comprehensive audit of every source field, nor does the project apply a general-purpose outlier-removal policy.

The separate taxi staging utility prepares Parquet batches for a PostgreSQL table named `urbix.stg_taxi_trips`. It computes trip duration and uses batched `COPY` operations. The repository does not currently include an established schema migration for that table or evidence of a completed live load.

## Exploratory Data Analysis

| Analysis stream | Measures and breakdowns |
|---|---|
| Taxi | Trip volume, total amount, average fare, distance, passenger count, trip duration, pickup hour and weekday, borough, pickup/drop-off zones, and 2025 congestion-fee summaries |
| EV charging | Session volume, energy delivered, average energy per session, charging duration, station-level throughput, session status, and date-based hourly/weekday summaries |

Taxi hourly analysis finds the highest trip counts at **18:00** in both January extracts. The borough summary is strongly concentrated in Manhattan. EV station analysis separates total energy from session volume, since a high-throughput station does not necessarily have the highest average energy per session.

## Business Questions

- How did taxi trip volume, total-amount revenue, average fare, and average distance differ between January 2024 and January 2025?
- Which hours and weekdays had the most taxi pickups in the analyzed periods?
- How is pickup activity distributed across NYC boroughs and taxi zones?
- What share of January 2025 trips recorded a positive CBD congestion fee?
- How much energy was delivered across the EV sessions in the analyzed snapshot?
- Which stations led by total energy, and how do session volume and average energy differ across stations?
- How do EV session status groups compare by session count and energy delivered?

## Power BI Dashboard Details

The repository's [`URBIX Report.pbix`](./URBIX%20Report.pbix) contains the following pages:

1. **Taxi Business Intelligence** — taxi KPIs, revenue comparison, hourly demand, and borough-level demand.
2. **EV Charging Intelligence** — session and energy KPIs, average energy per session, station counts, and the top 10 stations by energy.
3. **Executive Overview** — combined taxi and EV indicators, taxi revenue comparison, the top five EV stations, and key business insights.

The local CSV exports are intended as report inputs: `taxi_kpis.csv`, `hourly_demand.csv`, `borough_demand.csv`, and `ev_station_performance.csv`. The EV station export contains station-level session, energy, and duration aggregates. These generated exports are git-ignored; include them or provide a documented data refresh process if the report must refresh from a clean clone.

## Key Analytical Findings

### Taxi: January comparison

| KPI | January 2024 | January 2025 | Change |
|---|---:|---:|---:|
| Total trips | 2,946,624 | 3,475,226 | +17.9% |
| Total amount (reported as revenue) | $79,456,384.28 | $89,005,026.80 | +12.0% |
| Average fare | $18.18 | $17.08 | -6.0% |
| Average trip distance | 3.65 mi | 5.86 mi | +60.3% |
| Average passengers | 1.34 | 1.30 | -3.1% |
| Average trip duration | 15.61 min | 15.02 min | -3.8% |

The two periods are January-only extracts, not year-over-year full-year totals. Revenue here is calculated as the sum of `total_amount`; average fare is the mean of `fare_amount`.

### EV charging

| Measure | Observed value |
|---|---:|
| Charging sessions | 114,960 |
| Energy delivered | 2,519,197.62 kWh |
| Average energy per session | 21.91 kWh |
| Average charging duration | 176.64 min |
| Unique stations | 119 |
| Highest-energy station | EV0445 |
| EV0445 energy delivered | 246,462.20 kWh |

### Demand and station patterns

- **Taxi hourly demand:** 18:00 is the top hour in both exported January taxi summaries.
- **Taxi borough distribution:** Manhattan accounts for approximately 89% of pickups in both analyzed periods, based on the borough export.
- **EV station performance:** EV0445 leads by total energy delivered. Session volume and total energy are distinct measures; station rankings can differ depending on which KPI is used.
- **EV status mix:** In the notebook summary, `PAID` sessions make up 92.06% of sessions and 93.60% of energy; the remaining categories are `ROAMING` and `DISCONNECTED`.

**Data reconciliation note:** the supplied January 2024 trip KPI is **2,946,624**, while the available local `taxi_kpis.csv` reports **2,964,624**. The table above preserves the supplied verified figure, but the difference must be reconciled against the source Parquet and regenerated KPI export before treating the comparison as reproducible. The discrepancy changes the calculated trip growth rate.

## Business Insights and Recommendations

### Observed in the data

- Taxi total amount increased between the two January extracts while average fare decreased. Trip volume also increased in the supplied KPI summary; the mismatch noted above should be resolved before relying on its exact growth rate.
- Average recorded taxi distance is higher in the 2025 extract, while average duration is slightly lower. This is a descriptive comparison and does not by itself explain why the distributions differ.
- Taxi pickups are concentrated in Manhattan, and the strongest hourly demand in both exports is at 18:00.
- EV energy is not distributed evenly by station: EV0445 delivered the most energy in the analyzed snapshot. `PAID` is the dominant recorded session status.

### Recommendations to investigate (not proven outcomes)

- Reconcile the January 2024 trip count and refresh the CSV exports from the same source files before presenting final comparisons.
- Use the 18:00 taxi peak and borough concentration to guide follow-up analysis of supply allocation, with day-of-week and service coverage context before making operational changes.
- Review high-energy and high-volume charging stations separately; include connector availability and reliable downtime data before making capacity or maintenance decisions.
- Validate the date/time fields in the EV source before using intraday charging patterns for scheduling. The available analysis uses the dataset's `Date` field, which may not represent session start time.
- Add date coverage and data-quality checks to future refreshes so results can be compared consistently across snapshots.

## How to Run the Project

1. Clone the repository and open a terminal at its root.
2. Create and activate a Python environment:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

3. Install the declared dependencies and the additional notebook packages listed under [Installation and Dependencies](#installation-and-dependencies).
4. Ensure the source files are available at the paths expected by the notebooks. The taxi comparison notebooks use January 2024 and 2025 Parquet files; the EV notebooks expect the municipal charging workbook.
5. Open Jupyter from the repository root and run the notebooks in order:

   ```powershell
   jupyter lab
   ```

   Suggested analysis sequence: `01_ev_charging_eda.ipynb`, `02_nyc_taxi_eda.ipynb`, `03_taxi_business_analysis.ipynb`, then `04_ev_charging_business_analysis.ipynb`.
6. The business notebooks export Power BI CSV summaries to `data/processed/powerbi/`. Confirm that the output folder exists and that the export cells complete before refreshing the report.
7. Open `URBIX Report.pbix` in Power BI Desktop to view the report.

Some notebook cells contain machine-specific `E:\URBIX` paths. Update those input/output paths to the clone location before running the notebooks elsewhere. The EV workbook and generated CSVs are git-ignored and must be obtained or recreated locally.

## Installation and Dependencies

Install the project's declared dependencies:

```powershell
python -m pip install -r requirements.txt
```

For the analysis notebooks, also install the packages imported by the notebooks:

```powershell
python -m pip install pandas numpy matplotlib seaborn pyarrow openpyxl jupyter
```

The requirements file currently declares `psycopg2-binary` and `python-dotenv`; it does not pin or declare the full analysis environment. For repeatable notebook execution, capture and maintain a complete environment specification in a future update.

The staging/connection tests can be run without connecting to a live database:

```powershell
python -m unittest discover -s tests -p test_taxi_staging.py -v
```

`test_neon_connection.py` is an integration diagnostic. It requires a valid `DATABASE_URL`, network access, and an available PostgreSQL/Neon database. Never commit or share the URL or credentials. The connection utility loads local `.env` or `.env.local` files, which are excluded from Git.

## Limitations

- The analysis compares only January 2024 and January 2025 taxi records; it does not establish a full-year trend.
- The January 2024 trip total differs between the supplied KPI summary and the available Power BI CSV export. Reconcile this before presenting derived trip-growth claims.
- Raw and processed data, including the EV source workbook and Power BI CSV exports, are git-ignored. A clean clone will not contain all inputs needed to rerun the analysis.
- Some notebooks use absolute Windows paths, which limits portability until paths are made project-relative.
- The NYC Open Data EV snapshot can change over time. Its available date field may not support reliable intraday session analysis, and the published dataset has no latitude/longitude fields.
- The analysis is descriptive. It does not provide causal inference, forecasts, or machine-learning predictions.
- PostgreSQL/Neon connection and staging code exists, but the repository does not include a verified completed data load or a documented staging-table schema. SQL folders currently contain placeholders.
- Dashboard screenshots are not included; only the Power BI report file is present.

## Future Improvements

- Resolve the taxi trip-count discrepancy and add a reproducible KPI validation step.
- Replace hard-coded paths with project-relative configuration and document source-data acquisition.
- Add a complete, pinned notebook dependency file and record dataset snapshot dates.
- Add the staging-table DDL, make database ingestion repeatable, and test it against a controlled database environment.
- Validate EV session timestamps, invalidity rules, duplicate handling, and station identifiers before extending demand analysis.
- Add exported dashboard screenshots under `assets/dashboards/` and include concise captions.
- Enrich the EV analysis with verified location coordinates if spatial mapping is required.

## Author and Contact

**Pranav** · [GitHub profile](https://github.com/Pranav5738) · [URBIX repository](https://github.com/Pranav5738/URBIX)
