
from flask import Blueprint, render_template, request, jsonify

from app.database import (
    get_connection,
    find_product,
    save_lookup_history,
    get_recent_history,
    clear_lookup_history
)

from app.openfoodfacts import find_external_product

main = Blueprint("main", __name__)


@main.route("/")
def dashboard():
    try:
        connection = get_connection()
        connection.close()
        db_connected = True
    except Exception as error:
        print(f"Database connection error: {error}")
        db_connected = False

    return render_template(
        "dashboard.html",
        db_connected=db_connected
    )


@main.route("/api/search", methods=["POST"])
def search_product():
    data = request.get_json(silent=True) or {}
    barcode = str(data.get("barcode", "")).strip()

    if not barcode:
        return jsonify({
            "success": False,
            "message": "Please enter a barcode."
        }), 400

    if len(barcode) > 50:
        return jsonify({
            "success": False,
            "message": "Barcode is too long."
        }), 400

    try:
        # 1. Search the local product database
        local_product = find_product(barcode)

        if local_product:
            save_lookup_history(
                barcode,
                local_product["name"],
                "local",
                True
            )

            return jsonify({
                "success": True,
                "found": True,
                "source": "local",
                "product": local_product
            })

        # 2. Local product not found, query external API
        try:
            external_product = find_external_product(barcode)

        except RuntimeError as error:
            save_lookup_history(
                barcode,
                None,
                "api_error",
                False
            )

            return jsonify({
                "success": False,
                "found": False,
                "message": str(error)
            }), 502

        # 3. Product not found by either source
        if not external_product:
            save_lookup_history(
                barcode,
                None,
                "not_found",
                False
            )

            return jsonify({
                "success": True,
                "found": False,
                "source": "not_found",
                "message": "No product was found for this barcode."
            })

        # 4. External product found
        save_lookup_history(
            barcode,
            external_product["name"],
            "open_food_facts",
            True
        )

        return jsonify({
            "success": True,
            "found": True,
            "source": "open_food_facts",
            "product": external_product
        })

    except Exception as error:
        print(f"Product lookup error: {error}")

        return jsonify({
            "success": False,
            "message": "Something went wrong while searching. Check the application logs."
        }), 500


@main.route("/api/history", methods=["GET"])
def lookup_history():
    try:
        history = get_recent_history(10)

        return jsonify({
            "success": True,
            "history": history
        })

    except Exception as error:
        print(f"History error: {error}")

        return jsonify({
            "success": False,
            "message": "Unable to retrieve lookup history."
        }), 500


@main.route("/api/history/clear", methods=["DELETE"])
def delete_history():
    try:
        clear_lookup_history()

        return jsonify({
            "success": True,
            "message": "Lookup history cleared."
        })

    except Exception as error:
        print(f"History deletion error: {error}")

        return jsonify({
            "success": False,
            "message": "Unable to clear lookup history."
        }), 500
