# Hospital Value Tier Segmentation (Project B)

This project analyzes U.S. hospitals to identify **value tiers** based on cost and quality.  Using publicly available data from the CMS Provider Data Catalog, it compares Medicare Spending per Beneficiary (MSPB) against unplanned readmission measures to classify hospitals into **High Value**, **Medium Value**, **Low Value** or **Unknown** tiers.

## Objectives

1. **Data integration** – Load multiple CMS datasets (hospital characteristics, unplanned visit measures and MSPB costs) into a relational database.
2. **Data cleaning** – Convert textual scores to numeric, handle missing values and aggregate metrics at the facility level.
3. **Value tier classification** – Define cost and quality thresholds using medians and assign hospitals to value tiers.  Explore an alternative unsupervised approach using k‑means clustering.
4. **Insights & recommendations** – Highlight top and bottom performers, summarize value tiers by hospital type and rating, and provide actionable recommendations for health‑system leaders.
5. **Portfolio ready** – Package the code, data and report to demonstrate end‑to‑end analytics and storytelling skills.

## Repository contents

| Path | Description |
|---|---|
| `projectB.db` | SQLite database containing the cleaned tables: `hospital_info`, `unplanned_visits` and `mspb_hospital`. |
| `projectB_analysis.py` | Script to load the raw CSVs, select relevant columns and write them into `projectB.db`. |
| `projectB_analysis_value.py` | Script to compute average readmission scores, join MSPB cost data, assign value tiers and produce summary tables. |
| `projectB_visualizations.py` | Generates the scatter plot of cost vs readmission, tier counts bar chart, and top/bottom hospital charts. |
| `projectB_additional_analysis.py` | Produces extra analyses: histograms, rating-by-tier chart, tier distribution by hospital type, correlation matrix and k‑means clustering. |
| `projectB_facility_summary.csv` | Combined dataset with facility characteristics, average readmission score, MSPB cost and assigned value tier. |
| `projectB_tier_counts.csv` | Counts of hospitals by value tier. |
| `projectB_file_log.csv` | Log of source files and load timestamp. |
| `projectB_correlation_matrix.csv` | Pearson correlation matrix for cost, readmission and overall rating. |
| `projectB_kmeans_assignment.csv` | Cluster assignments from k‑means clustering. |
| `ProjectB_Report.md` | Detailed report summarizing the methodology, analysis results and recommendations. |
| `*.png` | Visualizations produced by the analysis scripts. |

## Getting started

1. **Install dependencies**

   ```bash
   python -m pip install pandas numpy matplotlib scikit-learn
   ```

2. **Data files**

   The raw CSV files from the CMS Provider Data Catalog are not included due to size.  Download the following datasets and place them in the project root (or update the paths in `projectB_analysis.py`):
   - *Hospital General Information*
   - *Unplanned Hospital Visits – Hospital*
   - *Medicare Hospital Spending Per Patient – Hospital*

3. **Create the database and summary tables**

   ```bash
   python projectB_analysis.py
   python projectB_analysis_value.py
   ```

4. **Generate charts and additional analyses**

   ```bash
   python projectB_visualizations.py
   python projectB_additional_analysis.py
   ```

## Key findings

- Over half of hospitals lack either MSPB cost or readmission data, making classification challenging.
- High‑value hospitals (≈14 % of facilities) combine low cost and low readmissions; low‑value hospitals (≈12 %) exhibit the opposite.
- Critical Access and VA hospitals are overrepresented in the high‑value tier, while many general acute‑care hospitals fall into the low‑value or unknown categories.
- The correlation matrix shows moderate negative relationships between cost, readmission and overall hospital rating, suggesting that improving quality can reduce both readmissions and spending.
- K‑means clustering confirms the three main value groupings but highlights a few facilities that differ from the median‑based classification.

For further details, see `ProjectB_Report.md` and the accompanying charts.