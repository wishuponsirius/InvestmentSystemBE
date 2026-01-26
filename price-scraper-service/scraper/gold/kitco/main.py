# scraper/gold/kitco/main.py

from .fetch import fetch_global_metals
from .db import insert_market_prices, kitco_data_to_rows

def run():
    data = fetch_global_metals()
    rows = kitco_data_to_rows(data)
    insert_market_prices(rows)

if __name__ == "__main__":
    run()

