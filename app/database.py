
import os
import pyodbc
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    server = os.getenv("DB_SERVER")
    database = os.getenv("DB_NAME")
    username = os.getenv("DB_USER")
    password = os.getenv("DB_PASSWORD")
    driver = os.getenv(
        "DB_DRIVER",
        "ODBC Driver 17 for SQL Server"
    )

    connection_string = (
        f"DRIVER={{{driver}}};"
        f"SERVER={server};"
        f"DATABASE={database};"
        f"UID={username};"
        f"PWD={password};"
        "Encrypt=yes;"
        "TrustServerCertificate=yes;"
        "Connection Timeout=10;"
    )

    return pyodbc.connect(connection_string)


def find_product(barcode):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT TOP 1
                ProductID,
                ProductCode,
                ProductDescription,
                CostPrice,
                RetailPrice,
                BarCode
            FROM dbo.Products
            WHERE BarCode = ?
        """, barcode)

        row = cursor.fetchone()

        if not row:
            return None

        return {
            "product_id": row.ProductID,
            "product_code": row.ProductCode,
            "name": row.ProductDescription.strip(),
            "cost_price": float(row.CostPrice),
            "retail_price": float(row.RetailPrice),
            "barcode": row.BarCode,
            "source": "local"
        }

    finally:
        connection.close()


def save_lookup_history(barcode, product_name, source, found):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO dbo.LookupHistory
                (Barcode, ProductName, Source, Found)
            VALUES (?, ?, ?, ?)
        """, barcode, product_name, source, found)

        connection.commit()

    finally:
        connection.close()


def get_recent_history(limit=10):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT TOP (?)
                LookupID,
                Barcode,
                ProductName,
                Source,
                Found,
                LookedUpAt
            FROM dbo.LookupHistory
            ORDER BY LookedUpAt DESC
        """, limit)

        rows = cursor.fetchall()

        return [
            {
                "id": row.LookupID,
                "barcode": row.Barcode,
                "name": row.ProductName or "Unknown product",
                "source": row.Source,
                "found": bool(row.Found),
                "looked_up_at": row.LookedUpAt.strftime(
                    "%d %b %Y, %H:%M"
                )
            }
            for row in rows
        ]

    finally:
        connection.close()


def clear_lookup_history():
    connection = get_connection()

    try:
        cursor = connection.cursor()
        cursor.execute("DELETE FROM dbo.LookupHistory")
        connection.commit()

    finally:
        connection.close()
