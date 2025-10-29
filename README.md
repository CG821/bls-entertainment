# BLS Entertainment Spending Analysis

Analysis of entertainment spending as a percentage of total consumer expenditures (1984-2023) using BLS Consumer Expenditure Survey data via the BLS API.

## Project Structure

```
bls-entertainment/
├── bls_entertainment.py          # Main analysis script
├── test_api.py                   # Quick API connectivity test
├── debug_api.py                  # Debug script to check data availability
├── search_series.py              # Tool to search BLS series reference files
├── find_entertainment_series.py  # Find entertainment-specific series
├── cx_series_lookup.py           # Parse reference files (work in progress)
├── BLS_SERIES_REFERENCE.md       # Documentation on BLS series structure
├── README.md                     # This file
├── outputs/
│   └── entertainment_time_series.csv  # Main results
├── cx.series                     # BLS reference: All series (181K+ entries, 30MB)
├── cx.item                       # BLS reference: Item codes
├── cx.demographics               # BLS reference: Demographic codes
├── cx.characteristics            # BLS reference: Characteristic codes
├── cx.category                   # BLS reference: Category codes
├── cx.subcategory                # BLS reference: Subcategory codes
├── cx.contacts                   # BLS reference: Contact info
└── cx.footnote                   # BLS reference: Footnote codes
```

## Quick Start

### 1. Test API Connection
```bash
python test_api.py
```
Verifies that the BLS API is accessible and returns data for 2022-2023.

### 2. Run Full Analysis
```bash
python bls_entertainment.py
```
Fetches all data (1984-2023) and produces:
- Console output with summary statistics
- CSV file: `outputs/entertainment_time_series.csv`

### 3. Search for Series
```bash
# Find entertainment series with specific demographics
python search_series.py ENTRTAIN -d LB02 -c 01

# Find cable/satellite TV series
python search_series.py CABLE -d LB02

# Find all entertainment subcategories
python search_series.py ENTRTAIN -d LB02 -n 100
```

## Current Results

### Entertainment Spending as % of Total (1984-2023)

| Metric | Value |
|--------|-------|
| Peak | 5.62% (2008) |
| Current (2023) | 4.70% |
| Average | 5.08% |
| Min | 4.70% (2023) |
| Max | 5.62% (2008) |

### Key Findings

**Financial Crisis (2008)**
- Entertainment peaked at 5.62% during financial crisis
- Counter-intuitive: consumers didn't cut entertainment despite economic stress

**Pandemic Era (2019-2023)**
- 2019: 4.90% (pre-pandemic baseline)
- 2020: 4.74% (lockdowns reduced spending)
- 2021: 5.33% (reopening bounce-back)
- 2022-2023: Declining to 4.70% (lowest in 40 years)

**Long-term Trend**
- Relatively stable 4.8%-5.6% range over 40 years
- Recent decline suggests shifting consumer priorities

## Series IDs Used

### Main Series
```python
ENTERTAINMENT_SERIES = "CXUENTRTAINLB0201M"  # Entertainment spending
TOTAL_EXP_SERIES = "CXUTOTALEXPLB0201M"      # Total expenditures
```

Both series:
- **Demographic**: LB02 (Income before taxes)
- **Characteristic**: 01 (All Consumer Units - aggregate)
- **Years**: 1984-2023 (annual)

### Available Entertainment Series by Income Level

The BLS provides 25 different entertainment series with income breakdowns:
- `CXUENTRTAINLB0201M` - All Consumer Units (aggregate)
- `CXUENTRTAINLB0202M` - Less than $5,000 income (1984-2015)
- `CXUENTRTAINLB0203M` - $5,000-$9,999 (1984-2015)
- ... (various income brackets)
- `CXUENTRTAINLB0223M` - $200,000+ income (2015-2023)

See `BLS_SERIES_REFERENCE.md` for complete documentation.

## Output Format

`outputs/entertainment_time_series.csv`:
```csv
year,entertainment_spending,total_spending,share_pct
1984,1055.0,21975.0,4.800910125142207
1985,1170.0,23490.0,4.980842911877394
...
2023,3635.0,77280.0,4.703674948240166
```

**Columns:**
- `year`: Survey year
- `entertainment_spending`: Average annual household entertainment spending ($)
- `total_spending`: Average annual household total spending ($)
- `share_pct`: Entertainment as percentage of total spending

## Data Source

**U.S. Bureau of Labor Statistics (BLS)**
- Survey: Consumer Expenditure Survey (CES)
- Data Type: Average annual expenditures
- Update Frequency: Annual (released in September for prior year)
- API: https://api.bls.gov/publicAPI/v2/

### How Data is Collected
- Monthly surveys of ~5,000 households
- Tracks all consumer spending across categories
- Published as annual averages
- Not seasonally adjusted (annual data only)

## Technical Details

### API Specifications
- **Endpoint**: https://api.bls.gov/publicAPI/v2/timeseries/data/
- **Method**: POST with JSON payload
- **Rate Limit**: 1 request per second (recommended)
- **Year Limit**: ~10-20 years per request (respected via chunking)
- **Auth**: Public access, no API key required

### Data Handling
- Splits 40-year range into 10-year chunks for API compliance
- Filters to annual data only (period "A01")
- Handles missing values (NaN) gracefully
- Includes division-by-zero protection in calculations
- Validates data completeness and warns of missing years

### File I/O
- Uses `pathlib.Path` for cross-platform compatibility
- Automatically creates `outputs/` directory
- Saves results as UTF-8 CSV

## Series Reference Files

The `cx.*` files are BLS reference documents describing available data:

| File | Records | Purpose |
|------|---------|---------|
| `cx.series` | 181,887 | Master list of all series IDs and metadata |
| `cx.item` | 1,198 | Item/category codes (food, housing, etc) |
| `cx.demographics` | 19 | Demographic breakdown options |
| `cx.characteristics` | 164 | Specific values for each demographic |
| `cx.category` | 5 | Top categories (Expenditures, Income, etc) |
| `cx.subcategory` | 51 | Subcategories (Entertainment, Food, etc) |

### To Find Other Series

1. **By search pattern**:
   ```bash
   python search_series.py CABLE        # Cable/satellite TV
   python search_series.py FOOD         # Food spending
   python search_series.py HOUSING      # Housing
   ```

2. **By demographics**:
   ```bash
   python search_series.py "" -d LB04   # By age group
   python search_series.py "" -d LB11   # By region
   ```

3. **Direct grep**:
   ```bash
   grep "TOTALEXP.*LB0201M" cx.series   # Total expenditure series
   ```

## Notes

### Data Quality
- All 40 years (1984-2023) successfully retrieved
- No missing data for primary series
- Income-segmented data varies in availability (1984-2023 for aggregates, 1984-2015 for older income brackets)

### Limitations
- Based on consumer survey data (sampling variability)
- Does not include all entertainment spending (e.g., excludes services included in housing)
- "Entertainment" per BLS definition may differ from other sources
- Values are averages across all consumer units (includes $0 spenders)

### Methodology Notes
- **Spending data**: Annual averages across all surveyed households
- **Calculation**: Entertainment % = Entertainment Spending / Total Spending × 100
- **Time periods**: Survey data represents annual spending (not cumulative)
- **No seasonality**: Using annual (A01) periods, not monthly

## Future Enhancements

Possible extensions to this analysis:

1. **Income segmentation**: Pull data for different income brackets
   - See list of `CXUENTRTAINLB02xxM` series above

2. **Entertainment subcategories**: Cable, sports tickets, pets, etc.
   - Need to find series IDs for subcategories
   - Update `cx_series_lookup.py` to parse these

3. **Visualizations**: Charts showing trends, income distribution

4. **Regional analysis**: By state/region (LB11 demographic)

5. **Age group analysis**: By age of reference person (LB04 demographic)

6. **Year-over-year changes**: Calculate deltas and growth rates

## References

- **BLS Main Site**: https://www.bls.gov/
- **CES Documentation**: https://www.bls.gov/cex/
- **API Documentation**: https://www.bls.gov/developers/
- **FTP Download**: https://download.bls.gov/pub/time.series/cx/
- **Series ID Lookup**: See `BLS_SERIES_REFERENCE.md`

## Contact

For BLS data questions:
- BLS Helpline: (202) 691-5200
- Email: cesinfo@bls.gov
- Hours: Mon-Fri 8:30am-5:00pm ET

---

**Last Updated**: October 29, 2025
**Data Current Through**: 2023 (Annual)
**Next Update**: September 2025 (for 2024 data)
