
from flask import Blueprint, render_template
from app.database import get_dashboard_stats, get_connection

main = Blueprint("main", __name__)


@main.route("/")
def dashboard():
    try:
        stats = get_dashboard_stats()
        db_connected = True
    except Exception as error:
        print(f"Database error: {error}")
        stats = {
            "total_products": 0,
            "unique_barcodes": 0
        }
        db_connected = False

    return render_template(
        "dashboard.html",
        stats=stats,
        db_connected=db_connected
    )


@main.route("/health")
def health():
    try:
        connection = get_connection()
        connection.close()
        return {"status": "connected"}, 200
    except Exception as error:
        return {"status": "disconnected", "error": str(error)}, 500
