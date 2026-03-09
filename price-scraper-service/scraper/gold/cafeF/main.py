from .regions import REGIONS
from .fetch import fetch_gold_by_region
from .db import insert_market_prices

TARGET_NAME = "Vàng miếng SJC 999.9"


def run():
    filtered_rows = []

    for index, region_name in REGIONS.items():
        print(f"Fetching region: {region_name} ({index})")

        rows = fetch_gold_by_region(index)

        for row in rows:
            if row.get("name") != TARGET_NAME:
                continue

            row["region_index"] = index
            filtered_rows.append(row)

    print(f"\nTotal SJC records: {len(filtered_rows)}")
    return filtered_rows


if __name__ == "__main__":
    rows = run()
    insert_market_prices(rows)
