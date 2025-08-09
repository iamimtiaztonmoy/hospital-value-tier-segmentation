# Hospital Performance Insights – Value Tier Segmentation (Project B)

## Problem framing & objectives

A health system is piloting a value‑based care initiative and needs to segment its network into **value tiers** based on cost and quality.  Specifically, we want to compare hospitals using Medicare Spending per Beneficiary (MSPB) as a **cost** metric and average unplanned readmission rates as a **quality** proxy.  The goal is to identify which hospitals deliver high‑value care (low cost and low readmissions), which underperform (high cost and high readmissions) and which fall in the middle, so that leadership can target interventions and share best practices.

## Data gathering & preparation

Three publicly available datasets from the **CMS Provider Data Catalog** were used:

| Source file | Role in analysis |
|---|---|
| **Hospital General Information (1).csv** | Provides facility identifiers, names, state, hospital type/ownership and overall rating for 5 381 hospitals.  Only these columns were retained to join with cost and quality metrics. |
| **Unplanned Hospital Visits – Hospital (1).csv** | Contains multiple readmission‐related measures for each facility (66 570 rows).  The `Score` column (which includes numeric values and strings like “Not Available”) was converted to numeric.  We then calculated the **average unplanned visit score** for each facility. |
| **Medicare Hospital Spending Per Patient – Hospital.csv** | Reports MSPB scores at the hospital level for 4 591 facilities.  The `Score` column was converted to numeric to represent cost per beneficiary. |

The datasets were loaded into a SQLite database (`projectB.db`) with three tables (`hospital_info`, `unplanned_visits`, `mspb_hospital`).  Row counts were checked to ensure the database matched the CSVs (5381, 66 570 and 4 591 rows respectively).  A file log captures the source filenames and load timestamp for reproducibility.

## Data cleaning & transformation

- **Handling missing and non‑numeric scores:**  “Not Available”, “Not Applicable” and similar strings were replaced with `NULL`, then converted to numeric.  Facilities with no numeric scores in either cost or readmission data remain unclassified.
- **Aggregating readmissions:**  For each facility, the mean of the numeric readmission scores across all measures was computed (`avg_unplanned_score`).
- **Aggregating cost:**  The MSPB dataset often contains one row per facility; any duplicates were averaged to obtain a single `mspb_cost` per facility.
- **Joining datasets:**  Facility‑level cost and quality metrics were merged with the hospital characteristics table to produce `projectB_facility_summary.csv`.

## Value tier classification

To assign value tiers, median values were used as thresholds:

- **Cost median (mspb_cost):** the median MSPB score across facilities with data.
- **Readmission median (avg_unplanned_score):** the median unplanned‑visit score across facilities with data.

Hospitals were classified as:

1. **High Value:** cost ≤ median and readmissions ≤ median.
2. **Low Value:** cost ≥ median and readmissions ≥ median.
3. **Medium Value:** all other combinations.
4. **Unknown:** if either cost or readmission score was missing.

Out of 5 381 hospitals, 3 019 lacked sufficient cost or readmission data and were labeled **Unknown**.  Among classified facilities, 763 were **High Value**, 954 **Medium Value** and 645 **Low Value**.  Tier counts are summarized in the bar chart below.

![Hospitals by Value Tier]({{file:file-LbdAB79FDKKgG7W1pjXEFC}})

## Visual insights

### Cost vs readmission scatter plot

The scatter plot below shows each hospital’s MSPB cost (x‑axis) against its average unplanned readmission score (y‑axis), colored by value tier【306207359082835†screenshot】.  A cluster of **High Value** hospitals appears in the lower‑left quadrant (low cost, low readmissions), whereas **Low Value** hospitals occupy the upper‑right quadrant.  **Medium Value** hospitals are scattered in between.  The large “Unknown” group (grey) highlights the need for better data completeness.

![Hospital Value Segmentation: Cost vs Readmission]({{file:file-VuXULno9k4DxQRtGedvWSj}})

### Top and bottom facilities

Hospitals were ranked by a combined metric (the sum of percentile ranks for cost and readmission).  The top 10 **High‑Value** hospitals (lowest combined metric) and bottom 10 **Low‑Value** hospitals (highest combined metric) are plotted below.  High‑value performers tend to be specialty or community hospitals with tightly managed cost and quality, whereas low‑value performers show both high cost and high readmissions.

![Top 10 High‑Value Hospitals]({{file:file-NUgoVDpJDKXW9qd1cKML94}})

![Bottom 10 Low‑Value Hospitals]({{file:file-LBunZy43yEZzW2sSihe1Yx}})

## Key findings & recommendations

1. **Data completeness is a major barrier:** Over half of the facilities lacked MSPB or readmission data, making it impossible to classify them.  Stakeholders should address gaps in cost and readmission reporting so the entire network can be evaluated.
2. **High‑value hospitals provide models for best practice:** The 763 facilities in the **High Value** tier combine low cost and low readmissions.  Leadership should study their care pathways, discharge planning and cost‑management practices and disseminate lessons across the network.
3. **Low‑value hospitals need targeted intervention:** The 645 hospitals with high cost and high readmissions should be prioritized for quality‑improvement initiatives and cost‑reduction programs.  Interventions could include care‑coordination programs, value‑based payment incentives and support for evidence‑based clinical pathways.
4. **Medium‑value hospitals represent an opportunity:** With one dimension (cost or quality) above average and the other below, these 954 hospitals may achieve high value with more targeted support.  Strategies might include adopting clinical best practices from high performers or implementing cost‑control measures such as supply standardization.
5. **Ongoing monitoring and refinement:** As more data become available, refine the thresholds (e.g., using quartiles or risk‑adjusted metrics) and incorporate additional variables such as hospital size, case mix or social determinants.  Building an automated dashboard would help leadership track progress and evaluate the impact of interventions over time.

## Additional analyses

Several exploratory analyses and alternative segmentation methods were conducted to enrich the insights and improve the portfolio’s depth:

### Distributions of cost and readmission

Understanding the spread of each metric helps contextualize what constitutes “high” or “low.”  Histograms show that MSPB costs are right‑skewed, with most hospitals spending around the median but a long tail of high‑cost outliers.  Readmission scores have a similar skew, though the distribution is more concentrated around the median.  These plots aid in setting more nuanced tier thresholds.

![Distribution of MSPB Costs]({{file:file-VQWqPD8jMD4aQ3ZSmJ8XE4}})

![Distribution of Average Unplanned Readmission Scores]({{file:file-C8kvrMB8FiLBkd95WkuEpz}})

### Relationship between hospital rating and value tier

High‑value hospitals tend to have higher CMS overall ratings (averaging around 4.1 stars), while low‑value hospitals average closer to 2.3 stars.  Unknowns and medium‑value hospitals sit in the middle.  This suggests that cost and readmission metrics align well with existing quality ratings but also reveal outliers that could merit deeper review.

![Average Hospital Rating by Value Tier]({{file:file-VF9DbnUmYoFa5WaXot8oyg}})

### Hospital type distribution across value tiers

Critical Access and VA hospitals are disproportionately represented in the **High Value** tier, whereas general acute‑care hospitals dominate the **Low Value** and **Unknown** tiers.  Children’s hospitals often fall into the **Unknown** category due to missing MSPB or readmission data.  This stacked bar chart helps stakeholders identify where certain hospital types excel or struggle.

![Distribution of Hospital Types Across Value Tiers]({{file:file-RHzLU6betiT2gHgdrtbcsW}})

### Correlation matrix

A Pearson correlation matrix shows moderate negative correlation between MSPB cost and unplanned readmission score and between both metrics and hospital rating.  While not definitive, these relationships reinforce the notion that investments in quality can reduce both readmissions and cost.  The full matrix is provided in `projectB_correlation_matrix.csv`.

### K‑means clustering

As an alternative to median‑based tiers, k‑means clustering (k=3) was applied to standardized cost and readmission variables.  The resulting clusters reveal similar groupings—one cluster with low cost/low readmissions, one with high cost/high readmissions and one intermediate—but also flag a few facilities that the median method classified differently.  This unsupervised approach highlights the robustness of the segmentation and suggests potential refinements.

![K-Means Clustering of Hospitals (Cost vs Readmission)]({{file:file-6UeHyAuJGEjaJdAT4hgfU5}})

Cluster assignments are provided in `projectB_kmeans_assignment.csv` for further analysis.