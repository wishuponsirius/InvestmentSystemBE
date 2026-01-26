# scraper/fetch.py

import requests

BASE_URL = "https://m.cafef.vn/du-lieu/Ajax/ajaxgoldprice.ashx"


def fetch_gold_by_region(region_index: str) -> list[dict]:
    params = {"index": region_index}
    response = requests.get(BASE_URL, params=params, timeout=10)
    response.raise_for_status()

    data = response.json()
    return data.get("Data", [])