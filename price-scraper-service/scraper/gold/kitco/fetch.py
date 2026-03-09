# scraper/gold/kitco/fetch.py

import requests
import time

KITCO_GQL_URL = "https://kdb-gw.prod.kitco.com/graphql"

QUERY = """
fragment MetalFragment on Metal {
  ID
  symbol
  currency
  name
  results {
    ...MetalQuoteFragment
  }
}

fragment MetalQuoteFragment on Quote {
  ID
  ask
  bid
  change
  changePercentage
  high
  low
  mid
  originalTime
  timestamp
  unit
}

query GoldRatios($timestamp: Int!) {
  gold: GetMetalQuoteV3(symbol: "AU", currency: "USD", timestamp: $timestamp) {
    ...MetalFragment
  }
  silver: GetMetalQuoteV3(symbol: "AG", currency: "USD", timestamp: $timestamp) {
    ...MetalFragment
  }
}
"""

HEADERS = {
    "Content-Type": "application/json",
    "User-Agent": "Mozilla/5.0"
}

def fetch_global_metals():
    payload = {
        "operationName": "GoldRatios",
        "query": QUERY,
        "variables": {
            "timestamp": int(time.time())
        }
    }

    r = requests.post(KITCO_GQL_URL, headers=HEADERS, json=payload)
    r.raise_for_status()
    return r.json()["data"]
