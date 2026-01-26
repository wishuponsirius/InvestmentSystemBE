from dotenv import load_dotenv
from pathlib import Path
import os
import requests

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
SOURCE_ID_CAFEF = 1
UNIT_LUONG = 1
CURRENCY_VND = "VND"

PRICE_MULTIPLIER = 10_000  # CafeF unit → VND

REGION_INDEX_TO_ID = {
    "11": 1,
    "00": 2,
    "13": 3,
    "07": 4,
    "14": 5,
    "21": 6,
}

def insert_market_prices(rows):
    payload = []

    for row in rows:
        region_id = REGION_INDEX_TO_ID.get(row["region_index"])
        if not region_id:
            continue  # safety guard

        payload.append({
            "asset_id": ASSET_ID_GOLD,
            "source_id": SOURCE_ID_CAFEF,
            "region_id": region_id,
            "unit_id": UNIT_LUONG,
            "currency_code": CURRENCY_VND,
            "buy_price": row["buyPrice"] * PRICE_MULTIPLIER,
            "sell_price": row["sellPrice"] * PRICE_MULTIPLIER,
            "timestamp": row["lastUpdated"]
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
