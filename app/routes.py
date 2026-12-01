from flask import Blueprint, jsonify, render_template, request
from app.database import clear_lookup_history, get_recent_history, save_lookup_history
from app.openfoodfacts import find_external_product
from app.openprices import find_uk_prices

main = Blueprint("main", __name__)

@main.get("/")
def dashboard():
    return render_template("dashboard.html")

@main.post("/api/search")
def search_product():
    data = request.get_json(silent=True) or {}
    barcode = str(data.get("barcode", "")).strip()
    if not barcode:
        return jsonify(success=False, message="Please enter a barcode."), 400
    if len(barcode) > 50:
        return jsonify(success=False, message="Barcode is too long."), 400
    try:
        product = find_external_product(barcode)
    except RuntimeError:
        save_lookup_history(barcode, None, "api_error", False)
        return jsonify(success=False, found=False,
            message="Open Food Facts is unavailable. Check your internet connection and try again."), 502
    if not product:
        save_lookup_history(barcode, None, "not_found", False)
        return jsonify(success=True, found=False, source="not_found",
            message="No product was found for this barcode in Open Food Facts.")
    save_lookup_history(barcode, product["name"], "open_food_facts", True)
    return jsonify(success=True, found=True, source="open_food_facts", product=product)

@main.get("/api/history")
def lookup_history():
    try:
        return jsonify(success=True, history=get_recent_history(10))
    except Exception:
        return jsonify(success=False, message="Unable to retrieve lookup history."), 500

@main.delete("/api/history/clear")
def delete_history():
    try:
        clear_lookup_history()
        return jsonify(success=True, message="Lookup history cleared.")
    except Exception:
        return jsonify(success=False, message="Unable to clear lookup history."), 500


@main.get("/api/prices/<barcode>")
def uk_prices(barcode):
    barcode = str(barcode).strip()
    if not barcode or len(barcode) > 50:
        return jsonify(success=False, message="Invalid barcode."), 400
    try:
        prices = find_uk_prices(barcode)
    except RuntimeError:
        return jsonify(success=False, prices=[],
            message="Open Prices is temporarily unavailable. Product lookup still works."), 502
    return jsonify(success=True, prices=prices,
        message=("UK price observations found." if prices else
                 "No UK GBP price observations were found for this barcode."))
