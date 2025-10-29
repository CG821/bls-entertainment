"""
Quick test of BLS API connection with our series IDs
"""

import requests
import json

BLS_API_URL = "https://api.bls.gov/publicAPI/v2/timeseries/data/"

# Test series IDs
ENTERTAINMENT_SERIES = "CXUENTRTAINLB0201M"
TOTAL_EXP_SERIES = "CXUTOTALEXPLB0201M"

def test_api():
    """Test API connection with a small date range"""

    print("Testing BLS API connection...")
    print(f"Entertainment Series: {ENTERTAINMENT_SERIES}")
    print(f"Total Expenditures Series: {TOTAL_EXP_SERIES}")
    print()

    # Test with 2022-2023 (small date range for quick test)
    payload = {
        "seriesid": [ENTERTAINMENT_SERIES, TOTAL_EXP_SERIES],
        "startyear": "2022",
        "endyear": "2023"
    }

    headers = {'Content-type': 'application/json'}

    try:
        print("Sending request to BLS API...")
        response = requests.post(
            BLS_API_URL,
            data=json.dumps(payload),
            headers=headers,
            timeout=30
        )
        response.raise_for_status()

        json_data = response.json()

        print(f"API Status: {json_data['status']}")
        print()

        if json_data['status'] != 'REQUEST_SUCCEEDED':
            print(f"Error: {json_data.get('message', 'Unknown error')}")
            return False

        # Parse and display results
        print("Data received successfully!")
        print()

        for series in json_data['Results']['series']:
            series_id = series['seriesID']
            print(f"Series ID: {series_id}")
            print(f"  Data points: {len(series['data'])}")

            # Show sample data
            for item in series['data'][:3]:
                print(f"    {item['year']} {item['period']}: ${item['value']} (footnotes: {item.get('footnotes', 'none')})")
            print()

        return True

    except requests.exceptions.Timeout:
        print("Error: Request timeout (30s)")
        return False
    except requests.exceptions.HTTPError as e:
        print(f"HTTP Error {response.status_code}: {e}")
        return False
    except requests.exceptions.RequestException as e:
        print(f"Error: {e}")
        return False
    except json.JSONDecodeError as e:
        print(f"Error parsing JSON response: {e}")
        return False

if __name__ == "__main__":
    success = test_api()
    print()
    if success:
        print("[SUCCESS] API test successful! Ready to run full analysis.")
    else:
        print("[FAILED] API test failed. Check series IDs or internet connection.")
