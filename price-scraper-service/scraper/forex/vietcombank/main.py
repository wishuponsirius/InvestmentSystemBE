# main.py
from .fetch import fetch_exchange_rates
from .db import insert_exchange_rates

def main():
    print("🚀 Starting Vietcombank exchange rate fetch...")

    try:
        fetched_at, rates = fetch_exchange_rates()
        print(f"📡 Fetched {len(rates)} rates @ {fetched_at}")

        insert_exchange_rates(fetched_at, rates)

        print("✅ Exchange rates ingestion finished successfully")

    except Exception as e:
        print("❌ Exchange rate ingestion FAILED")
        print("💥 Error:", e)
        raise  # re-raise so CI / cron can detect failure


if __name__ == "__main__":
    main()
