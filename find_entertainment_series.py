"""
Quick lookup for entertainment series using grep on the cx.series file
"""

import subprocess
import re

def find_series(pattern):
    """Use grep to find matching series"""
    try:
        result = subprocess.run(
            ['grep', pattern, 'cx.series'],
            capture_output=True,
            text=True
        )
        return result.stdout.strip().split('\n') if result.stdout else []
    except:
        return []

def parse_series_line(line):
    """Parse a series line from cx.series"""
    parts = line.split('\t')
    if len(parts) >= 9:
        return {
            'series_id': parts[0].strip(),
            'seasonal': parts[1].strip(),
            'category': parts[2].strip(),
            'subcategory': parts[3].strip(),
            'item': parts[4].strip(),
            'demographics': parts[5].strip(),
            'characteristics': parts[6].strip(),
            'process': parts[7].strip(),
            'title': parts[8].strip(),
            'begin_year': parts[10].strip() if len(parts) > 10 else '',
            'end_year': parts[12].strip() if len(parts) > 12 else ''
        }
    return None

print("=" * 120)
print("BLS Entertainment Series Lookup (All Consumer Units)")
print("=" * 120)
print()

# Find all entertainment series with LB02 demographic and 01 characteristic
print("Main Entertainment Series (LB02 = Income Before Taxes, 01 = All Consumer Units):")
print("-" * 120)

lines = find_series('ENTRTAIN.*LB0201M')
entertainment_series = []

for line in lines:
    if line.strip():
        parsed = parse_series_line(line)
        if parsed:
            entertainment_series.append(parsed)
            print(f"{parsed['series_id']}: {parsed['title'][:80]}")
            print(f"  Years: {parsed['begin_year']} - {parsed['end_year']}")
            print()

print()
print("=" * 120)
print("Summary of Available Entertainment Series by Item Code:")
print("=" * 120)
print()

# Group by item code
items = {}
for s in entertainment_series:
    item = s['item']
    if item not in items:
        items[item] = []
    items[item].append(s['series_id'])

for item in sorted(items.keys()):
    print(f"{item}: {', '.join(items[item])}")

print()
print("=" * 120)
print("To use in your analysis, add these series IDs to bls_entertainment.py:")
print("=" * 120)
print()

# Find the main ones
main_ent = [s for s in entertainment_series if s['item'] == 'ENTRTAIN']
if main_ent:
    print(f"ENTERTAINMENT_SERIES = \"{main_ent[0]['series_id']}\"")

# Total expenditure
total_lines = find_series('TOTALEXP.*LB0201M')
for line in total_lines:
    if line.strip():
        parsed = parse_series_line(line)
        if parsed:
            print(f"TOTAL_EXP_SERIES = \"{parsed['series_id']}\"")
            break
