from dotenv import load_dotenv
from pathlib import Path
import os
import requests
import time
from datetime import datetime, timedelta, timezone


VN_TZ = timezone(timedelta(hours=7))

# Load shared .env from monorepo root
BASE_DIR = Path(__file__).resolve()


# Loop up until the .env is found or we reach the file system root
while not (BASE_DIR / ".env").exists():
    parent = BASE_DIR.parent
    if parent == BASE_DIR:  # We have reached the root directory
        raise FileNotFoundError("Could not find project root containing '.env' file")
    BASE_DIR = parent

ENV_PATH = BASE_DIR / ".env"
load_dotenv(dotenv_path=ENV_PATH)

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    raise RuntimeError("Supabase env vars not loaded")

HEADERS = {
    "apikey": SUPABASE_KEY,
    "Authorization": f"Bearer {SUPABASE_KEY}",
    "Content-Type": "application/json",
    "Prefer": "resolution=ignore-duplicates,return=minimal"
}


TABLE_URL = f"{SUPABASE_URL}/rest/v1/market_price_raw"

# ---- Static IDs from seed ----
ASSET_ID_GOLD = 1
ASSET_ID_SILVER = 2
SOURCE_ID_KITCO = 2
REGION_ID_GLOBAL = 8
UNIT_OUNCE = 2
CURRENCY_VND = "USD"
METAL_TO_ASSET_ID = {
    "gold": ASSET_ID_GOLD,
    "silver": ASSET_ID_SILVER,
    # add later:
    # "platinum": ASSET_ID_PLATINUM,
    # "palladium": ASSET_ID_PALLADIUM,
}

def kitco_data_to_rows(data):
    rows = []

    for metal_key, asset_id in METAL_TO_ASSET_ID.items():
        metal = data.get(metal_key)
        if not metal:
            continue

        results = metal.get("results")
        if not results:
            continue

        quote = results[0]

        rows.append({
            "asset_id": asset_id,
            "bid": quote["bid"],
            "ask": quote["ask"],
            "timestamp": datetime.fromtimestamp(
    quote["timestamp"], tz=timezone.utc
).astimezone(VN_TZ).isoformat()
        })

    return rows


def insert_market_prices(rows):
    payload = []
    now = int(time.time())

    for row in rows:
        payload.append({
            "asset_id": row["asset_id"],      
            "source_id": SOURCE_ID_KITCO,
            "region_id": REGION_ID_GLOBAL,
            "unit_id": UNIT_OUNCE,
            "currency_code": CURRENCY_VND,
            "buy_price": row["bid"],          
            "sell_price": row["ask"],       
            "timestamp": row.get("timestamp", now)  
        })

    if not payload:
        print("⚠️ No rows to insert")
        return

    r = requests.post(TABLE_URL, headers=HEADERS, json=payload)

    if r.status_code == 409:
        print("⚠️ Duplicate data detected — skipped insert")
        return

    if r.status_code not in (200, 201):
        print("❌ Insert failed:", r.text)
        r.raise_for_status()

    print(f"✅ Inserted {len(payload)} rows into market_price_raw")