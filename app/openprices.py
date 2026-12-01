"""Read-only client for UK price observations from Open Prices."""
import requests
API_URL = "https://prices.openfoodfacts.org/api/v1/prices"
HEADERS = {"User-Agent": "StockScan/1.1 (Barcode Product Lookup)"}

def _is_uk(location):
    if not isinstance(location, dict): return False
    code = str(location.get("osm_address_country_code") or "").lower()
    country = str(location.get("osm_address_country") or "").lower()
    return code == "gb" or country in {"united kingdom", "uk", "great britain"}

def _location_label(location):
    if not isinstance(location, dict): return "UK location not specified"
    name = location.get("osm_name") or location.get("osm_display_name") or "Retailer/location not specified"
    label = str(name)
    for value in (location.get("osm_address_city"), location.get("osm_address_postcode")):
        if value and str(value).lower() not in label.lower(): label += ", " + str(value)
    return label

def find_uk_prices(barcode):
    try:
        response = requests.get(API_URL, headers=HEADERS,
            params={"product_code": barcode, "page_size": 50}, timeout=12)
        response.raise_for_status()
        payload = response.json()
    except (requests.RequestException, ValueError) as error:
        raise RuntimeError("Open Prices is currently unavailable.") from error
    records = payload.get("results", []) if isinstance(payload, dict) else payload
    if not isinstance(records, list): records = []
    matches = []
    for record in records:
        if not isinstance(record, dict) or str(record.get("currency") or "").upper() != "GBP": continue
        location = record.get("location") or {}
        if not _is_uk(location): continue
        try: amount = float(record.get("price"))
        except (TypeError, ValueError): continue
        if amount < 0: continue
        matches.append({
            "price": amount, "currency": "GBP", "date": record.get("date") or "",
            "location": _location_label(location),
            "retailer": location.get("osm_brand") or location.get("osm_name") or "Retailer not specified",
            "discounted": bool(record.get("price_is_discounted")),
            "regular_price": record.get("price_without_discount"), "source": "Open Prices"})
    matches.sort(key=lambda item: item["date"], reverse=True)
    return matches[:20]
