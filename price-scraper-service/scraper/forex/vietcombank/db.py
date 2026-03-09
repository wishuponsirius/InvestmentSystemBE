# db.py
from dotenv import load_dotenv
from pathlib import Path
import os
import requests
from datetime import datetime

# ---- Load .env (same logic you already use) ----
BASE_DIR = Path(__file__).resolve()
while not (BASE_DIR / ".env").exists():
    parent = BASE_DIR.parent
    if parent == BASE_DIR:
        raise FileNotFoundError("Could not find project root containing '.env'")
    BASE_DIR = parent

load_dotenv(BASE_DIR / ".env")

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

TABLE_URL = f"{SUPABASE_URL}/rest/v1/exchange_rates"

# ---- Static IDs ----
SOURCE_ID_VIETCOMBANK = 3
BASE_CURRENCY_VND = "VND"

def insert_exchange_rates(fetched_at: str, rates: list[dict]):
    """
    Insert Vietcombank exchange rates into Supabase.
    """
    # Convert Vietcombank datetime → ISO
    timestamp = datetime.strptime(
        fetched_at, "%m/%d/%Y %I:%M:%S %p"
    ).isoformat()

    payload = []

    for r in rates:
        payload.append({
            "currency_code": r["currency"],
            "buy_price": r["buy"],
            "transfer_price": r["transfer"],
            "sell_price": r["sell"],
            "source_id": SOURCE_ID_VIETCOMBANK,
            "base_currency_code": BASE_CURRENCY_VND,
            "timestamp": timestamp,
        })

    if not payload:
        print("⚠️ No exchange rates to insert")
        return

    resp = requests.post(TABLE_URL, headers=HEADERS, json=payload)

    if resp.status_code == 409:
        print("⚠️ Duplicate exchange rates — skipped")
        return

    if resp.status_code not in (200, 201):
        print("❌ Insert failed:", resp.text)
        resp.raise_for_status()

    print(f"✅ Inserted {len(payload)} exchange rates")
