"""
BLS Series Search Tool
Search for specific series in the cx.series reference file
"""

import sys
import argparse

def search_series(pattern, field=None, demographics=None, characteristics=None):
    """Search cx.series for matching patterns"""

    results = []

    with open('cx.series', 'r') as f:
        lines = f.readlines()

    # Skip header
    for line in lines[1:]:
        parts = line.split('\t')

        if len(parts) < 9:
            continue

        series_id = parts[0].strip()
        category = parts[2].strip()
        subcategory = parts[3].strip()
        item_code = parts[4].strip()
        demo_code = parts[5].strip()
        char_code = parts[6].strip()
        title = parts[8].strip()
        begin_year = parts[10].strip() if len(parts) > 10 else ''
        end_year = parts[12].strip() if len(parts) > 12 else ''

        # Apply filters
        if pattern.upper() not in series_id and pattern.upper() not in title:
            continue

        if field and field not in (category, subcategory, item_code):
            continue

        if demographics and demo_code != demographics:
            continue

        if characteristics and char_code != characteristics:
            continue

        results.append({
            'series_id': series_id,
            'title': title,
            'item_code': item_code,
            'demographics': demo_code,
            'characteristics': char_code,
            'begin_year': begin_year,
            'end_year': end_year
        })

    return results

def main():
    parser = argparse.ArgumentParser(
        description='Search BLS CX series by pattern, category, demographics, etc.'
    )
    parser.add_argument('pattern', help='Pattern to search (e.g., "ENTRTAIN", "CABLE")')
    parser.add_argument('-d', '--demographics', help='Filter by demographics code (e.g., LB02)')
    parser.add_argument('-c', '--characteristics', help='Filter by characteristics code (e.g., 01)')
    parser.add_argument('-f', '--field', help='Filter by category/subcategory/item')
    parser.add_argument('-n', '--number', type=int, default=20, help='Max results to show (default 20)')

    args = parser.parse_args()

    results = search_series(
        args.pattern,
        field=args.field,
        demographics=args.demographics,
        characteristics=args.characteristics
    )

    if not results:
        print(f"No series found matching '{args.pattern}'")
        if args.demographics:
            print(f"  Demographics: {args.demographics}")
        if args.characteristics:
            print(f"  Characteristics: {args.characteristics}")
        return

    print(f"Found {len(results)} series matching '{args.pattern}'")
    print()

    # Show results
    for i, result in enumerate(results[:args.number], 1):
        print(f"{i}. {result['series_id']}")
        print(f"   Title: {result['title'][:90]}")
        print(f"   Data: {result['begin_year']} - {result['end_year']}")
        print(f"   Item: {result['item_code']} | Demographics: {result['demographics']} | Characteristics: {result['characteristics']}")
        print()

    if len(results) > args.number:
        print(f"... and {len(results) - args.number} more results")
        print(f"Use -n {len(results)} to see all results")

if __name__ == '__main__':
    main()
