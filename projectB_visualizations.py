"""
Project B Visualizations

This script generates key figures for the Project B analysis based on the facility summary
created in `projectB_analysis_value.py`. The visualizations include:

1. **Cost vs Readmission Scatter Plot**: Plots Medicare spending per beneficiary (mspb_cost)
   against average unplanned visit score (avg_unplanned_score). Points are colored by
   the assigned value tier (High Value, Medium Value, Low Value, Unknown) to visualize
   how facilities cluster in the cost-quality plane.
2. **Value Tier Counts Bar Chart**: A simple bar plot showing the number of hospitals in
   each value tier.
3. **Top and Bottom Facilities**: Two horizontal bar charts displaying the top 10 high-value
   hospitals (lowest cost and readmissions) and the 10 lowest-value hospitals (highest
   cost and readmissions). Facilities with missing data are excluded from ranking.

The resulting PNG files are saved into the shared `/home/oai/share` directory.
"""

import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

def load_summary(path: Path) -> pd.DataFrame:
    return pd.read_csv(path)

def plot_scatter(df: pd.DataFrame, out_path: Path):
    """Create a scatter plot of cost vs readmission score colored by value tier."""
    plt.figure(figsize=(8, 6))
    # Use a color map for tiers
    tier_colors = {
        'High Value': '#2ca02c',
        'Medium Value': '#ff7f0e',
        'Low Value': '#d62728',
        'Unknown': '#7f7f7f'
    }
    for tier, color in tier_colors.items():
        subset = df[df['value_tier'] == tier]
        plt.scatter(subset['mspb_cost'], subset['avg_unplanned_score'], s=20, alpha=0.6, label=tier, c=color)
    plt.xlabel('Medicare Spending per Beneficiary (Cost)')
    plt.ylabel('Average Unplanned Readmission Score')
    plt.title('Hospital Value Segmentation: Cost vs Readmission')
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_path)
    plt.close()

def plot_tier_counts(df: pd.DataFrame, out_path: Path):
    """Plot the number of hospitals in each value tier."""
    counts = df['value_tier'].value_counts().reindex(['High Value', 'Medium Value', 'Low Value', 'Unknown'])
    plt.figure(figsize=(6, 4))
    counts.plot(kind='bar', color=['#2ca02c', '#ff7f0e', '#d62728', '#7f7f7f'])
    plt.ylabel('Number of Hospitals')
    plt.title('Hospitals by Value Tier')
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    plt.savefig(out_path)
    plt.close()

def plot_top_bottom(df: pd.DataFrame, out_path_high: Path, out_path_low: Path):
    """Plot top 10 and bottom 10 hospitals based on both cost and readmission."""
    # Drop facilities with missing cost or readmission
    df_valid = df.dropna(subset=['mspb_cost', 'avg_unplanned_score']).copy()
    # Rank by combined z-score or just sum of standardized metrics
    df_valid['combined_metric'] = df_valid['mspb_cost'].rank(pct=True) + df_valid['avg_unplanned_score'].rank(pct=True)
    # High-value hospitals: smallest combined metric
    top10 = df_valid.nsmallest(10, 'combined_metric')
    bottom10 = df_valid.nlargest(10, 'combined_metric')
    # Plot high-value hospitals
    plt.figure(figsize=(8, 5))
    plt.barh(top10['facilityName'], top10['combined_metric'], color='#2ca02c')
    plt.xlabel('Combined Rank (Lower is Better)')
    plt.title('Top 10 High-Value Hospitals')
    plt.gca().invert_yaxis()
    plt.tight_layout()
    plt.savefig(out_path_high)
    plt.close()
    # Plot low-value hospitals
    plt.figure(figsize=(8, 5))
    plt.barh(bottom10['facilityName'], bottom10['combined_metric'], color='#d62728')
    plt.xlabel('Combined Rank (Higher is Worse)')
    plt.title('Bottom 10 Low-Value Hospitals')
    plt.gca().invert_yaxis()
    plt.tight_layout()
    plt.savefig(out_path_low)
    plt.close()

def main():
    summary_path = Path('/home/oai/share/projectB_facility_summary.csv')
    df = load_summary(summary_path)
    # Generate plots
    plot_scatter(df, Path('/home/oai/share/projectB_scatter_value.png'))
    plot_tier_counts(df, Path('/home/oai/share/projectB_tier_counts_plot.png'))
    plot_top_bottom(df, Path('/home/oai/share/projectB_top_high_value.png'), Path('/home/oai/share/projectB_bottom_low_value.png'))
    print('Plots created successfully.')


if __name__ == '__main__':
    main()