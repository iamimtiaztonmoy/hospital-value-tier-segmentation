"""
Project B Data Gathering and Preparation Script

This script performs the initial steps of Project B as outlined in the Notion module:

1. **List and map source files**: Loads the raw CSVs containing hospital information, unplanned
   hospital visit measures, and Medicare hospital spending per patient.
2. **Choose relevant fields**: Selects only the columns needed for downstream analyses, such as
   facility identifiers, hospital characteristics, scores and date ranges.
3. **Import CSVs into a relational database**: Creates a SQLite database (`projectB.db`) and
   writes each cleaned table into its own table. This mirrors the guidance to use PowerQuery
   or another data warehouse to structure your data.
4. **Data validation**: Confirms that the row counts in the SQLite tables match the number
   of rows in the original CSVs and provides a quick preview of the loaded data.
5. **Documentation**: Records a log of the filenames and load timestamps, which can be
   appended to your portfolio or data catalog.

Run this script from the project root with Python 3. It assumes the raw CSV files are stored
in the `/home/oai/share` directory (the shared volume inside the container). You can adjust
the input paths as needed.
"""

import pandas as pd
import sqlite3
import datetime
from pathlib import Path

def load_and_select_columns(file_path: Path, columns: list[str], rename_map: dict[str, str] = None) -> pd.DataFrame:
    """Load a CSV file and select/rename specified columns.

    Args:
        file_path: Path to the CSV file.
        columns: List of columns to retain from the CSV.
        rename_map: Optional mapping of original column names to new names.

    Returns:
        DataFrame with only the selected (and optionally renamed) columns.
    """
    # Read the CSV using low_memory=False to avoid dtype warnings on large columns
    df = pd.read_csv(file_path, low_memory=False)
    # Select only the desired columns
    df = df[columns].copy()
    # Rename columns if a map is provided
    if rename_map:
        df = df.rename(columns=rename_map)
    return df


def build_projectB_database():
    """Main routine to build the projectB SQLite database and generate a file log."""
    # Define paths to raw CSVs
    base_dir = Path('/home/oai/share')
    files = {
        'hospital_info': base_dir / 'Hospital_General_Information (1).csv',
        'unplanned_visits': base_dir / 'Unplanned_Hospital_Visits-Hospital (1).csv',
        'mspb_hospital': base_dir / 'Medicare_Hospital_Spending_Per_Patient-Hospital.csv',
    }

    # Column selections and rename mappings
    hosp_cols = ['Facility ID', 'Facility Name', 'State', 'Hospital Type', 'Hospital Ownership', 'Hospital overall rating']
    hosp_rename = {
        'Facility ID': 'facilityID',
        'Facility Name': 'facilityName',
        'State': 'state',
        'Hospital Type': 'hospitalType',
        'Hospital Ownership': 'hospitalOwnership',
        'Hospital overall rating': 'hospitalOverallRating',
    }

    unplanned_cols = ['Facility ID', 'Measure Name', 'Score', 'Start Date', 'End Date']
    unplanned_rename = {
        'Facility ID': 'facilityID',
        'Measure Name': 'measureName',
        'Score': 'score',
        'Start Date': 'startDate',
        'End Date': 'endDate',
    }

    mspb_cols = ['Facility ID', 'Score', 'Start Date', 'End Date']
    mspb_rename = {
        'Facility ID': 'facilityID',
        'Score': 'score',
        'Start Date': 'startDate',
        'End Date': 'endDate',
    }

    # Load datasets
    hosp_df = load_and_select_columns(files['hospital_info'], hosp_cols, hosp_rename)
    unplanned_df = load_and_select_columns(files['unplanned_visits'], unplanned_cols, unplanned_rename)
    mspb_df = load_and_select_columns(files['mspb_hospital'], mspb_cols, mspb_rename)

    # Connect to SQLite database (will create if not exists)
    db_path = Path('/home/oai/share/projectB.db')
    conn = sqlite3.connect(db_path)

    # Write dataframes to SQLite tables
    hosp_df.to_sql('hospital_info', conn, if_exists='replace', index=False)
    unplanned_df.to_sql('unplanned_visits', conn, if_exists='replace', index=False)
    mspb_df.to_sql('mspb_hospital', conn, if_exists='replace', index=False)

    # Data validation: verify row counts match original files
    validation_results = {
        'hospital_info': {
            'csv_rows': sum(1 for _ in open(files['hospital_info'])) - 1,
            'db_rows': conn.execute('SELECT COUNT(*) FROM hospital_info').fetchone()[0],
        },
        'unplanned_visits': {
            'csv_rows': sum(1 for _ in open(files['unplanned_visits'])) - 1,
            'db_rows': conn.execute('SELECT COUNT(*) FROM unplanned_visits').fetchone()[0],
        },
        'mspb_hospital': {
            'csv_rows': sum(1 for _ in open(files['mspb_hospital'])) - 1,
            'db_rows': conn.execute('SELECT COUNT(*) FROM mspb_hospital').fetchone()[0],
        },
    }

    # Build file log with timestamps
    log_entries = []
    timestamp = datetime.datetime.utcnow().isoformat()
    for name, path in files.items():
        log_entries.append({
            'file': path.name,
            'load_timestamp': timestamp,
        })

    log_df = pd.DataFrame(log_entries)
    log_df.to_csv('/home/oai/share/projectB_file_log.csv', index=False)

    # Close connection
    conn.close()

    # Return validation results for printing or debugging
    return validation_results


if __name__ == '__main__':
    results = build_projectB_database()
    print("Data load validation results:")
    for table, counts in results.items():
        print(f"{table}: {counts['csv_rows']} rows in CSV, {counts['db_rows']} rows in DB")