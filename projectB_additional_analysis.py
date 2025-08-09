"""
Additional analysis and visualizations for Project B.

This script expands upon the initial value-tier segmentation analysis by exploring
distributions, correlations, and categorical relationships. It generates several
additional charts to enrich a portfolio:

1. **Histogram of MSPB Costs** – distribution of Medicare spending per patient across
   hospitals with non-null cost data.
2. **Histogram of Readmission Scores** – distribution of average unplanned visit
   scores across hospitals with non-null quality data.
3. **Average Hospital Rating by Value Tier** – bar chart showing how the overall
   CMS hospital rating (1–5 stars) varies across High, Medium, Low and Unknown
   value tiers.
4. **Value Tier by Hospital Type** – stacked bar chart indicating how different
   hospital types (e.g. Acute Care, Critical Access, Children’s, VA) are distributed
   among the value tiers.
5. **Correlation Matrix** – computes correlations between cost, readmission and
   hospital rating to highlight relationships.
6. **K-Means Clustering** – an unsupervised clustering of hospitals based on cost
   and readmission scores, with a scatter plot colored by cluster.  This shows
   whether an alternative, data-driven segmentation aligns with the simple
   median-based tiers.

The script reads the facility summary produced in previous steps and writes
out the new figures into the `/home/oai/share` directory.
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from pathlib import Path


def load_summary(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    return df


def plot_histogram(series: pd.Series, title: str, xlabel: str, out_path: Path, bins: int = 30):
    plt.figure(figsize=(7, 4))
    plt.hist(series.dropna(), bins=bins, color='#1f77b4', edgecolor='black', alpha=0.7)
    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel('Count')
    plt.tight_layout()
    plt.savefig(out_path)
    plt.close()


def plot_avg_rating_by_tier(df: pd.DataFrame, out_path: Path):
    # Convert rating to numeric; handle 'Not Available'
    df['rating_numeric'] = pd.to_numeric(df['hospitalOverallRating'], errors='coerce')
    avg_ratings = df.groupby('value_tier')['rating_numeric'].mean()
    plt.figure(figsize=(6, 4))
    avg_ratings.reindex(['High Value', 'Medium Value', 'Low Value', 'Unknown']).plot(kind='bar', color='#17becf')
    plt.ylabel('Average Hospital Overall Rating')
    plt.title('Average Hospital Rating by Value Tier')
    plt.xticks(rotation=45, ha='right')
    plt.ylim(0, 5)
    plt.tight_layout()
    plt.savefig(out_path)
    plt.close()


def plot_tier_by_type(df: pd.DataFrame, out_path: Path):
    # Build cross-tab of hospital type vs value tier
    crosstab = pd.crosstab(df['hospitalType'], df['value_tier'])
    # Reorder columns for consistency
    crosstab = crosstab[['High Value', 'Medium Value', 'Low Value', 'Unknown']].fillna(0)
    crosstab.plot(kind='bar', stacked=True, figsize=(10, 6), colormap='tab20')
    plt.ylabel('Number of Hospitals')
    plt.title('Distribution of Hospital Types Across Value Tiers')
    plt.legend(title='Value Tier', bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.tight_layout()
    plt.savefig(out_path)
    plt.close()


def compute_correlations(df: pd.DataFrame) -> pd.DataFrame:
    # Prepare numeric columns
    df_numeric = df[['mspb_cost', 'avg_unplanned_score', 'hospitalOverallRating']].copy()
    df_numeric['hospitalOverallRating'] = pd.to_numeric(df_numeric['hospitalOverallRating'], errors='coerce')
    # Compute correlation matrix
    corr = df_numeric.corr(method='pearson')
    return corr


def perform_kmeans_clustering(df: pd.DataFrame, out_path: Path):
    # Select records with non-null cost and readmission
    df_valid = df.dropna(subset=['mspb_cost', 'avg_unplanned_score']).copy()
    features = df_valid[['mspb_cost', 'avg_unplanned_score']]
    # Standardize features
    scaler = StandardScaler()
    features_scaled = scaler.fit_transform(features)
    # Use 3 clusters for comparability to value tiers
    kmeans = KMeans(n_clusters=3, random_state=42)
    clusters = kmeans.fit_predict(features_scaled)
    df_valid['cluster'] = clusters
    # Plot clusters
    plt.figure(figsize=(8, 6))
    colors = ['#9467bd', '#8c564b', '#e377c2']
    for cluster_id, color in enumerate(colors):
        subset = df_valid[df_valid['cluster'] == cluster_id]
        plt.scatter(subset['mspb_cost'], subset['avg_unplanned_score'], s=20, alpha=0.6, label=f'Cluster {cluster_id+1}', c=color)
    plt.xlabel('Medicare Spending per Beneficiary (Cost)')
    plt.ylabel('Average Unplanned Readmission Score')
    plt.title('K-Means Clustering of Hospitals (Cost vs Readmission)')
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_path)
    plt.close()
    return df_valid[['facilityID', 'cluster']]


def main():
    summary_path = Path('/home/oai/share/projectB_facility_summary.csv')
    df = load_summary(summary_path)
    # Histograms
    plot_histogram(df['mspb_cost'], 'Distribution of MSPB Costs', 'MSPB Cost', Path('/home/oai/share/projectB_hist_cost.png'))
    plot_histogram(df['avg_unplanned_score'], 'Distribution of Average Unplanned Readmission Scores', 'Average Unplanned Score', Path('/home/oai/share/projectB_hist_readmission.png'))
    # Average rating by tier
    plot_avg_rating_by_tier(df, Path('/home/oai/share/projectB_avg_rating_tier.png'))
    # Tier distribution by hospital type
    plot_tier_by_type(df, Path('/home/oai/share/projectB_tier_by_type.png'))
    # Compute correlations and save to CSV
    corr_matrix = compute_correlations(df)
    corr_matrix.to_csv('/home/oai/share/projectB_correlation_matrix.csv')
    # Perform k-means clustering and save cluster assignments
    kmeans_assignment = perform_kmeans_clustering(df, Path('/home/oai/share/projectB_kmeans_clusters.png'))
    kmeans_assignment.to_csv('/home/oai/share/projectB_kmeans_assignment.csv', index=False)
    print('Additional analysis complete.')


if __name__ == '__main__':
    main()