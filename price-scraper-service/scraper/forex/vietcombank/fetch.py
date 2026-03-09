# fetch.py
import requests
import xml.etree.ElementTree as ET

API_URL = "https://portal.vietcombank.com.vn/Usercontrols/TVPortal.TyGia/pXML.aspx?b=10"


def _parse_number(value: str | None):
    """
    Convert Vietcombank number strings to float.
    '-' → None
    '25,962.00' → 25962.0
    """
    if not value or value == "-":
        return None
    return float(value.replace(",", ""))


def fetch_exchange_rates():
    """
    Fetch and parse exchange rates from Vietcombank.

    Returns:
        fetched_at (str): datetime string from API
        rates (list[dict]): normalized exchange rate rows
    """
    resp = requests.get(API_URL, timeout=10)
    resp.raise_for_status()

    root = ET.fromstring(resp.text)

    fetched_at = root.findtext("DateTime")

    rates: list[dict] = []

    for exrate in root.findall("Exrate"):
        rates.append({
            "currency": exrate.attrib["CurrencyCode"],
            "buy": _parse_number(exrate.attrib.get("Buy")),
            "transfer": _parse_number(exrate.attrib.get("Transfer")),
            "sell": _parse_number(exrate.attrib.get("Sell")),
        })

    return fetched_at, rates


# ---- Local smoke test ----
if __name__ == "__main__":
    fetched_at, rates = fetch_exchange_rates()
    print("Fetched at:", fetched_at)
    print("Sample rows:", rates[:3])
