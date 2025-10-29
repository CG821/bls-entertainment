# BLS Consumer Expenditure Survey (CX) Series Reference

## Overview
The files in the `bls-entertainment` directory contain BLS Consumer Expenditure Survey data lookup tables. These "CX" files are not a specific file format, but rather a **dataset identifier** and reference documentation structure.

## File Descriptions

| File | Purpose | Size |
|------|---------|------|
| `cx.series` | Master list of all ~182K series IDs available | 30MB |
| `cx.item` | Item/category codes (1,198 categories) | 68KB |
| `cx.demographics` | Demographic breakdown codes (19 types) | 861B |
| `cx.characteristics` | Characteristic codes (164 options) | 8.2KB |
| `cx.category` | Top-level categories (Expenditures, Income, etc) | 238B |
| `cx.subcategory` | Subcategories (Entertainment, Food, etc) | 1.2KB |
| `cx.contacts` | BLS contact information | 519B |
| `cx.footnote` | Footnote codes and meanings | 999B |

## Series ID Structure

A BLS CX series ID follows this pattern:
```
CXU[ITEM_CODE][DEMOGRAPHICS_CODE][CHARACTERISTICS_CODE]M
```

### Example: `CXUENTRTAINLB0201M`
- `CXU` = Consumer Expenditure survey prefix
- `ENTRTAIN` = Entertainment item code
- `LB02` = Demographics: "Income before taxes"
- `01` = Characteristics: "All Consumer Units"
- `M` = Monthly data indicator

## Key Demographics Codes

| Code | Meaning |
|------|---------|
| `LB01` | Quintiles of income before taxes (5 income brackets) |
| `LB02` | **Income before taxes** (detailed income ranges) ⭐ **Most detailed** |
| `LB04` | Age of reference person |
| `LB05` | Size of consumer unit |
| `LB11` | Region of residence |
| `LB15` | Deciles of income before taxes (10 income brackets) |

## Entertainment-Related Series

### Main Series (All Consumer Units)
These are the primary series for analyzing aggregate entertainment spending:

| Series ID | Title | Years |
|-----------|-------|-------|
| `CXUENTRTAINLB0201M` | **Entertainment** by Income: All Consumer Units | 1984-2023 |
| `CXUTOTALEXPLB0201M` | **Total Expenditures** by Income: All Consumer Units | 1984-2023 |

### Entertainment Subcategories
The BLS breaks entertainment into these major categories:
- **Fees and admissions** - Theater, sports, events, etc.
- **Audio and visual equipment/services** - TVs, stereos, streaming services
- **Pets, toys, hobbies** - Pet supplies, toys, hobby equipment
- **Other entertainment** - Newspapers, books, games

> **Note**: Subcategory series use different demographic codes. To find entertainment subcategories for "All Consumer Units", search `cx.series` for patterns like `CXUFEEADMS.*LB0201M`, etc.

## How to Find Series

### Method 1: Use the Lookup Script
```bash
python find_entertainment_series.py
```

### Method 2: Manual Search
Search `cx.series` for your criteria:
```bash
# All entertainment series with LB02 demographic
grep "ENTRTAIN.*LB0201M" cx.series

# Specific subcategory (e.g., fees & admissions)
grep "FEESADMS.*LB0201M" cx.series

# By age group
grep ".*LB0401M" cx.series
```

### Method 3: Column-by-Column Breakdown
The `cx.series` file is tab-delimited with these columns:
1. `series_id` - The ID you need for the API
2. `seasonal` - Seasonal adjustment indicator
3. `category_code` - EXPEND, INCOME, etc.
4. `subcategory_code` - ENTRTAIN, FOOD, HOUSING, etc.
5. `item_code` - Specific item
6. `demographics_code` - LB01, LB02, LB04, etc.
7. `characteristics_code` - 01=All, 02+=Specific groups
8. `process_code` - Data processing indicator
9. `series_title` - Human-readable description
10-13. Begin/end year and period info

## Data Characteristics Codes (LB02 Example)

When using `LB02` (Income Before Taxes) demographic:
- `01` = **All Consumer Units** ⭐ (Aggregate)
- `02` = Less than $5,000 income
- `03` = $5,000 to $9,999
- `04` = $10,000 to $14,999
- ... (continues through higher income brackets)
- `23` = $200,000 and more

## Current Project Series

For `entertainment_time_series.csv` analysis:
```python
ENTERTAINMENT_SERIES = "CXUENTRTAINLB0201M"  # Entertainment spending
TOTAL_EXP_SERIES = "CXUTOTALEXPLB0201M"      # Total expenditures
```

These series provide:
- All consumer units aggregated (no income segmentation)
- Annual data (A01 period)
- Years 1984-2023

## API Usage

When making BLS API calls, use the series IDs exactly as shown:
```python
payload = {
    "seriesid": ["CXUENTRTAINLB0201M", "CXUTOTALEXPLB0201M"],
    "startyear": "2020",
    "endyear": "2023"
}
```

See `bls_entertainment.py` for complete API implementation.

## References
- BLS Consumer Expenditure Survey: https://www.bls.gov/cex/
- API Documentation: https://www.bls.gov/developers/
- FTP Data: https://download.bls.gov/pub/time.series/cx/
