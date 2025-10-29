"""
BLS CX Series Lookup Tool
Parse and explore all available entertainment series from reference files
"""

import pandas as pd
from pathlib import Path

# File paths
DATA_DIR = Path(".")
SERIES_FILE = DATA_DIR / "cx.series"
ITEM_FILE = DATA_DIR / "cx.item"
DEMOGRAPHICS_FILE = DATA_DIR / "cx.demographics"
CHARACTERISTICS_FILE = DATA_DIR / "cx.characteristics"

def load_reference_files():
    """Load all BLS reference files"""
    print("Loading BLS reference files...")

    # Load with appropriate delimiters
    series_df = pd.read_csv(SERIES_FILE, sep="\t")
    item_df = pd.read_csv(ITEM_FILE, sep="\t")
    demo_df = pd.read_csv(DEMOGRAPHICS_FILE, sep="\t")
    char_df = pd.read_csv(CHARACTERISTICS_FILE, sep="\t")

    print(f"  Series: {len(series_df)} entries")
    print(f"  Items: {len(item_df)} entries")
    print(f"  Demographics: {len(demo_df)} entries")
    print(f"  Characteristics: {len(char_df)} entries")
    print()

    return series_df, item_df, demo_df, char_df

def find_entertainment_series(series_df, demo_df, char_df):
    """Find all entertainment series for All Consumer Units demographic"""

    print("Entertainment Series Available (All Consumer Units):")
    print("=" * 100)
    print()

    # Filter for entertainment subcategory with LB02 demographic and 01 characteristic (All CUs)
    ent_series = series_df[
        (series_df['subcategory_code'] == 'ENTRTAIN') &
        (series_df['demographics_code'] == 'LB02') &
        (series_df['characteristics_code'] == '01')
    ].copy()

    print(f"Found {len(ent_series)} entertainment series")
    print()

    # Display in readable format
    for idx, row in ent_series.iterrows():
        series_id = row['series_id']
        title = row['series_title']
        begin = row['begin_year']
        end = row['end_year']

        print(f"Series ID: {series_id}")
        print(f"  Title: {title}")
        print(f"  Data Range: {begin} - {end}")
        print()

    return ent_series

def get_entertainment_subcategories(series_df, item_df):
    """Find all entertainment subcategories"""

    print("Entertainment Subcategories Available:")
    print("=" * 100)
    print()

    # Get all items under ENTRTAIN category
    ent_items = item_df[item_df['category_code'] == 'ENTRTAIN'].copy()

    print(f"Found {len(ent_items)} entertainment items/subcategories")
    print()

    for idx, row in ent_items.iterrows():
        item_code = row['item_code']
        item_name = row['item_text']
        level = row['display_level']

        indent = "  " * int(level)
        print(f"{indent}{item_code}: {item_name}")

    print()
    return ent_items

def find_series_by_item(series_df, item_code, demo_code='LB02', char_code='01'):
    """Find series for specific entertainment item"""

    matching = series_df[
        (series_df['item_code'] == item_code) &
        (series_df['demographics_code'] == demo_code) &
        (series_df['characteristics_code'] == char_code) &
        (series_df['category_code'] == 'EXPEND')
    ]

    if len(matching) > 0:
        return matching[['series_id', 'series_title', 'begin_year', 'end_year']].to_dict('records')
    return []

def main():
    # Load files
    series_df, item_df, demo_df, char_df = load_reference_files()

    # Show entertainment series
    ent_series = find_entertainment_series(series_df, demo_df, char_df)

    # Show subcategories
    ent_items = get_entertainment_subcategories(series_df, item_df)

    # Find series for specific items
    print("Specific Entertainment Item Series (All Consumer Units):")
    print("=" * 100)
    print()

    key_items = ['ENTRTAIN', 'FEESADMS', 'AUDVISUAL', 'PETPLAY', 'OTHERENT']

    for item in key_items:
        matching_series = find_series_by_item(series_df, item)
        if matching_series:
            print(f"Item: {item}")
            for s in matching_series:
                series_id = s['series_id']
                title = s['series_title']
                print(f"  {series_id}: {title}")
            print()
        else:
            print(f"Item: {item} - NO SERIES FOUND")
            print()

if __name__ == "__main__":
    main()
