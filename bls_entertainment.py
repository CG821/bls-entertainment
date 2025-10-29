"""
BLS Consumer Expenditure Survey - Entertainment Longitudinal Analysis
Pull entertainment spending as % of total consumer expenditures from 1984-2023

Data source: BLS LABSTAT Database
Series IDs follow pattern: CXU[ITEM][DEMOGRAPHICS][CHARACTERISTIC]M
"""

import pandas as pd
import requests
import json
from datetime import datetime
from pathlib import Path
import time

# BLS API endpoint (public, no key required for basic usage)
BLS_API_URL = "https://api.bls.gov/publicAPI/v2/timeseries/data/"

# Series IDs we need:
# Entertainment spending for all consumer units
# NOTE: These series IDs should be verified against BLS Consumer Expenditure Survey database
# Format: CXU[ITEM][DEMOGRAPHICS][CHARACTERISTIC]M
# See: https://www.bls.gov/cex/
ENTERTAINMENT_SERIES = "CXUENTRTAINLB0201M"  # Entertainment, All CUs
TOTAL_EXP_SERIES = "CXUTOTALEXPLB0201M"      # Average annual expenditures, All CUs

# We'll also pull the subcategories
FEES_ADMISSIONS_SERIES = "CXUFEESADMSLB0101M"  # Fees and admissions
AUDIO_VISUAL_SERIES = "CXUAUDVISELLB0101M"     # Audio and visual equipment/services
PETS_TOYS_SERIES = "CXUPETSPLAYLB0101M"        # Pets, toys, hobbies
OTHER_ENT_SERIES = "CXUOTHERENTLB0101M"        # Other entertainment

def fetch_bls_series(series_ids, start_year=1984, end_year=2023):
    """
    Fetch data from BLS API for given series IDs
    
    Parameters:
    -----------
    series_ids : list
        List of BLS series IDs to fetch
    start_year : int
        Starting year for data (default 1984)
    end_year : int  
        Ending year for data (default 2023)
        
    Returns:
    --------
    dict : Dictionary with series_id as keys and DataFrames as values
    """
    
    # BLS API limits to 20 years per request and 50 series
    # We'll need to make multiple requests if date range > 20 years
    
    all_data = {}
    
    # Split into 10-year chunks (BLS API sometimes limits to ~10 years per request)
    year_ranges = []
    current_start = start_year
    while current_start <= end_year:
        current_end = min(current_start + 9, end_year)
        year_ranges.append((current_start, current_end))
        current_start = current_end + 1
    
    print(f"Fetching {len(series_ids)} series across {len(year_ranges)} time periods...")
    
    for idx, (start, end) in enumerate(year_ranges):
        print(f"  Fetching data for {start}-{end}...")

        # Construct API request
        payload = {
            "seriesid": series_ids,
            "startyear": str(start),
            "endyear": str(end)
        }

        headers = {'Content-type': 'application/json'}

        try:
            response = requests.post(
                BLS_API_URL,
                data=json.dumps(payload),
                headers=headers,
                timeout=30
            )
            response.raise_for_status()

            json_data = response.json()

            if json_data['status'] != 'REQUEST_SUCCEEDED':
                print(f"    Warning: {json_data.get('message', 'Unknown error')}")
                continue

            # Parse response
            for series in json_data['Results']['series']:
                series_id = series['seriesID']

                if series_id not in all_data:
                    all_data[series_id] = []

                for item in series['data']:
                    all_data[series_id].append({
                        'year': int(item['year']),
                        'period': item['period'],
                        'value': float(item['value']) if item['value'] != '-' else None,
                        'footnotes': item.get('footnotes', '')
                    })

            # Rate limiting: add delay between requests (BLS recommends 1 request per second)
            if idx < len(year_ranges) - 1:
                time.sleep(0.5)

        except requests.exceptions.Timeout:
            print(f"    Error: Request timeout (30s) for {start}-{end}")
            continue
        except requests.exceptions.HTTPError as e:
            print(f"    HTTP Error {response.status_code} for {start}-{end}: {e}")
            continue
        except requests.exceptions.RequestException as e:
            print(f"    Error fetching data for {start}-{end}: {e}")
            continue
    
    # Convert to DataFrames
    result = {}
    for series_id, data in all_data.items():
        df = pd.DataFrame(data)
        # Filter to annual data only (period A01)
        df = df[df['period'] == 'A01'].copy()
        df = df.sort_values('year').reset_index(drop=True)
        result[series_id] = df
        print(f"  {series_id}: {len(df)} years of data")
    
    return result

def calculate_entertainment_share(entertainment_df, total_df):
    """
    Calculate entertainment as % of total expenditures

    Parameters:
    -----------
    entertainment_df : DataFrame
        Entertainment spending data
    total_df : DataFrame
        Total expenditures data

    Returns:
    --------
    DataFrame : Merged data with calculated share
    """

    # Merge on year
    merged = entertainment_df.merge(
        total_df[['year', 'value']],
        on='year',
        suffixes=('_ent', '_total')
    )

    # Data validation: check for missing or invalid values
    if merged['value_ent'].isna().any() or merged['value_total'].isna().any():
        print("  Warning: Found missing values (NaN) in data")
        # Drop rows with NaN values
        merged = merged.dropna(subset=['value_ent', 'value_total'])

    # Calculate share with division-by-zero protection
    merged['share_pct'] = merged.apply(
        lambda row: (row['value_ent'] / row['value_total'] * 100)
                    if row['value_total'] > 0 else None,
        axis=1
    )

    # Rename columns for clarity
    merged = merged.rename(columns={
        'value_ent': 'entertainment_spending',
        'value_total': 'total_spending'
    })

    return merged[['year', 'entertainment_spending', 'total_spending', 'share_pct']]

def main():
    """
    Main execution function
    """
    
    print("=" * 70)
    print("BLS Consumer Expenditure Survey - Entertainment Analysis")
    print("=" * 70)
    print()
    
    # Define series to fetch
    # TODO: Update subcategory series IDs to use 02 demographic like main series
    series_to_fetch = [
        ENTERTAINMENT_SERIES,
        TOTAL_EXP_SERIES,
        # FEES_ADMISSIONS_SERIES,
        # AUDIO_VISUAL_SERIES,
        # PETS_TOYS_SERIES,
        # OTHER_ENT_SERIES
    ]
    
    # Fetch data
    print("Step 1: Fetching data from BLS API...")
    data = fetch_bls_series(series_to_fetch, start_year=1984, end_year=2023)
    print()
    
    # Check what we got
    if ENTERTAINMENT_SERIES not in data or TOTAL_EXP_SERIES not in data:
        print("ERROR: Could not fetch required series")
        print("Available series:", list(data.keys()))
        return None

    # Check data completeness
    ent_years = set(data[ENTERTAINMENT_SERIES]['year'])
    total_years = set(data[TOTAL_EXP_SERIES]['year'])
    expected_years = set(range(1984, 2024))
    missing_years = expected_years - (ent_years & total_years)

    if missing_years:
        print(f"Warning: Missing data for {len(missing_years)} year(s): {sorted(missing_years)}")
    print()
    
    # Calculate entertainment share
    print("Step 2: Calculating entertainment share of wallet...")
    entertainment_share = calculate_entertainment_share(
        data[ENTERTAINMENT_SERIES],
        data[TOTAL_EXP_SERIES]
    )
    print(f"  Calculated {len(entertainment_share)} years of data")
    print()
    
    # Display summary statistics
    print("Step 3: Summary Statistics")
    print("-" * 70)
    print(f"Time period: {entertainment_share['year'].min()}-{entertainment_share['year'].max()}")
    print(f"Entertainment spending range: ${entertainment_share['entertainment_spending'].min():.0f} - ${entertainment_share['entertainment_spending'].max():.0f}")
    print(f"Share of wallet range: {entertainment_share['share_pct'].min():.2f}% - {entertainment_share['share_pct'].max():.2f}%")
    print(f"Current (2023) share: {entertainment_share[entertainment_share['year']==2023]['share_pct'].values[0]:.2f}%")
    print()
    
    # Show key inflection points
    print("Step 4: Key Inflection Points")
    print("-" * 70)
    
    # Peak and trough
    peak_year = entertainment_share.loc[entertainment_share['share_pct'].idxmax(), 'year']
    peak_share = entertainment_share.loc[entertainment_share['share_pct'].idxmax(), 'share_pct']
    trough_year = entertainment_share.loc[entertainment_share['share_pct'].idxmin(), 'year']
    trough_share = entertainment_share.loc[entertainment_share['share_pct'].idxmin(), 'share_pct']
    
    print(f"Peak share: {peak_share:.2f}% in {peak_year:.0f}")
    print(f"Trough share: {trough_share:.2f}% in {trough_year:.0f}")
    print()
    
    # Pandemic impact
    print("Pandemic Impact (2019-2023):")
    pandemic_period = entertainment_share[entertainment_share['year'].between(2019, 2023)]
    for _, row in pandemic_period.iterrows():
        print(f"  {row['year']:.0f}: ${row['entertainment_spending']:.0f} ({row['share_pct']:.2f}% of total)")
    print()
    
    # Save results
    print("Step 5: Saving results...")
    # Create output directory if it doesn't exist
    output_dir = Path("outputs")
    output_dir.mkdir(exist_ok=True)

    output_file = output_dir / "entertainment_time_series.csv"
    entertainment_share.to_csv(output_file, index=False)
    print(f"  Saved to: {output_file.resolve()}")
    print()
    
    # Create a detailed output with subcategories if available
    if all(s in data for s in [FEES_ADMISSIONS_SERIES, AUDIO_VISUAL_SERIES, PETS_TOYS_SERIES, OTHER_ENT_SERIES]):
        print("Step 6: Processing subcategory data...")
        
        detailed_df = entertainment_share.copy()
        
        # Add subcategories
        for series_id, col_name in [
            (FEES_ADMISSIONS_SERIES, 'fees_admissions'),
            (AUDIO_VISUAL_SERIES, 'audio_visual'),
            (PETS_TOYS_SERIES, 'pets_toys'),
            (OTHER_ENT_SERIES, 'other_entertainment')
        ]:
            if series_id in data:
                subcat = data[series_id][['year', 'value']].rename(columns={'value': col_name})
                detailed_df = detailed_df.merge(subcat, on='year', how='left')
        
        # Calculate shares of entertainment with division-by-zero protection
        for col in ['fees_admissions', 'audio_visual', 'pets_toys', 'other_entertainment']:
            if col in detailed_df.columns:
                detailed_df[f'{col}_pct_of_ent'] = detailed_df.apply(
                    lambda row: (row[col] / row['entertainment_spending'] * 100)
                                if row['entertainment_spending'] > 0 else None,
                    axis=1
                )
        
        # Save detailed version
        detailed_file = output_dir / "entertainment_detailed_time_series.csv"
        detailed_df.to_csv(detailed_file, index=False)
        print(f"  Saved detailed data to: {detailed_file.resolve()}")
        print()
    
    print("=" * 70)
    print("Analysis complete!")
    print("=" * 70)
    
    return entertainment_share

if __name__ == "__main__":
    results = main()