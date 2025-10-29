"""
Debug script to see what years are returned for each series
"""

import requests
import json

BLS_API_URL = "https://api.bls.gov/publicAPI/v2/timeseries/data/"

ENTERTAINMENT_SERIES = "CXUENTRTAINLB0201M"
TOTAL_EXP_SERIES = "CXUTOTALEXPLB0201M"

payload = {
    "seriesid": [ENTERTAINMENT_SERIES, TOTAL_EXP_SERIES],
    "startyear": "1984",
    "endyear": "2023"
}

headers = {'Content-type': 'application/json'}

response = requests.post(
    BLS_API_URL,
    data=json.dumps(payload),
    headers=headers,
    timeout=30
)

json_data = response.json()

print("Data returned from BLS API:")
print()

for series in json_data['Results']['series']:
    series_id = series['seriesID']
    years = sorted(set([int(item['year']) for item in series['data']]))
    print(f"Series: {series_id}")
    print(f"  Years: {years}")
    print(f"  Count: {len(years)}")
    print()
