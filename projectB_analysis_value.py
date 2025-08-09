"""
Project B Analysis and Value Segmentation

This script connects to the `projectB.db` SQLite database created during the data gathering stage
and performs the core analysis for Project B. The health system seeks to categorize hospitals
into value tiers based on cost (Medicare Spending per Beneficiary, MSPB) and quality
(unplanned readmission scores).

Steps performed:

1. **Load tables**: Reads `hospital_info`, `unplanned_visits` and `mspb_hospital` from the
   SQLite database into pandas DataFrames.
2. **Data cleaning**: Converts `score` columns to numeric where possible, removing
   non-numeric or missing values. Calculates the average unplanned visit score per facility
   and merges MSPB cost data.
3. **Value tier assignment**: Uses the median cost and median readmission score as
   thresholds to classify each facility into `High Value`, `Medium Value` or `Low Value`:

   - **High Value**: cost ≤ median and readmission score ≤ median
   - **Low Value**: cost ≥ median and readmission score ≥ median
   - **Medium Value**: all other combinations

4. **Summary statistics**: Outputs the number of hospitals in each tier and computes
   descriptive statistics for cost and readmission scores per tier.
5. **Visualization data preparation**: Saves intermediate datasets (facility summary and
   tier counts) as CSV files for downstream visualization or reporting.

Run this script after `projectB_analysis.py` has generated the `projectB.db` database.
"""

import sqlite3
import pandas as pd
from pathlib import Path


def load_data(db_path: Path) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load tables from the SQLite database into pandas DataFrames."""
    conn = sqlite3.connect(db_path)
    hosp_df = pd.read_sql_query("SELECT * FROM hospital_info", conn)
    unplanned_df = pd.read_sql_query("SELECT * FROM unplanned_visits", conn)
    mspb_df = pd.read_sql_query("SELECT * FROM mspb_hospital", conn)
    conn.close()
    return hosp_df, unplanned_df, mspb_df


def preprocess_unplanned(unplanned_df: pd.DataFrame) -> pd.DataFrame:
    """Clean and aggregate unplanned visit scores per facility.

    Args:
        unplanned_df: Raw unplanned visits data.

    Returns:
        DataFrame with columns: facilityID, avg_unplanned_score.
    """
    df = unplanned_df.copy()
    # Replace non-numeric entries with NaN and convert to float
    df['score_numeric'] = pd.to_numeric(df['score'], errors='coerce')
    # Group by facility and compute mean of numeric scores
    agg = df.groupby('facilityID', as_index=False)['score_numeric'].mean().rename(columns={'score_numeric': 'avg_unplanned_score'})
    return agg


def preprocess_mspb(mspb_df: pd.DataFrame) -> pd.DataFrame:
    """Clean MSPB data and return cost per facility.

    Args:
        mspb_df: Raw MSPB per hospital data.

    Returns:
        DataFrame with columns: facilityID, mspb_cost.
    """
    df = mspb_df.copy()
    df['score_numeric'] = pd.to_numeric(df['score'], errors='coerce')
    # Some facilities may have multiple rows (unlikely but join anyway)
    agg = df.groupby('facilityID', as_index=False)['score_numeric'].mean().rename(columns={'score_numeric': 'mspb_cost'})
    return agg


def assign_value_tiers(df: pd.DataFrame) -> pd.DataFrame:
    """Assign value tiers based on median cost and median readmission score.

    Args:
        df: DataFrame with columns facilityID, mspb_cost, avg_unplanned_score.

    Returns:
        DataFrame with additional 'value_tier' column.
    """
    # Compute medians excluding NaN
    cost_median = df['mspb_cost'].median()
    readmission_median = df['avg_unplanned_score'].median()
    def classify(row):
        if pd.isna(row['mspb_cost']) or pd.isna(row['avg_unplanned_score']):
            return 'Unknown'
        if row['mspb_cost'] <= cost_median and row['avg_unplanned_score'] <= readmission_median:
            return 'High Value'
        if row['mspb_cost'] >= cost_median and row['avg_unplanned_score'] >= readmission_median:
            return 'Low Value'
        return 'Medium Value'
    df['value_tier'] = df.apply(classify, axis=1)
    return df


def main():
    # Paths
    db_path = Path('/home/oai/share/projectB.db')

    # Load data
    hosp_df, unplanned_df, mspb_df = load_data(db_path)

    # Process unplanned visits and MSPB
    unplanned_summary = preprocess_unplanned(unplanned_df)
    mspb_summary = preprocess_mspb(mspb_df)

    # Merge summaries with hospital info
    # Prepare facilityID as string for consistent merges
    facility_summary = hosp_df[['facilityID', 'facilityName', 'state', 'hospitalType', 'hospitalOwnership', 'hospitalOverallRating']].copy()
    facility_summary['facilityID'] = facility_summary['facilityID'].astype(str)
    # Convert keys in summary tables to string as well
    unplanned_summary['facilityID'] = unplanned_summary['facilityID'].astype(str)
    mspb_summary['facilityID'] = mspb_summary['facilityID'].astype(str)
    # Merge summaries
    facility_summary = facility_summary.merge(unplanned_summary, on='facilityID', how='left')
    facility_summary = facility_summary.merge(mspb_summary, on='facilityID', how='left')

    # Assign value tiers
    facility_summary = assign_value_tiers(facility_summary)

    # Save summary to CSV
    facility_summary.to_csv('/home/oai/share/projectB_facility_summary.csv', index=False)

    # Summary statistics by tier
    tier_counts = facility_summary['value_tier'].value_counts(dropna=False).reset_index()
    tier_counts.columns = ['value_tier', 'n_hospitals']
    tier_counts.to_csv('/home/oai/share/projectB_tier_counts.csv', index=False)

    # Print simple summary
    print("Value tier counts:")
    print(tier_counts)


if __name__ == '__main__':
    main()