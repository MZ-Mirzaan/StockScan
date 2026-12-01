
import os
import pyodbc
from dotenv import load_dotenv

# Load database configuration
load_dotenv()

SERVER = os.getenv("DB_SERVER")
DATABASE = os.getenv("DB_NAME")
USERNAME = os.getenv("DB_USER")
PASSWORD = os.getenv("DB_PASSWORD")
DRIVER = os.getenv("DB_DRIVER", "ODBC Driver 18 for SQL Server")


def test_connection():
    connection_string = (
        f"DRIVER={{{DRIVER}}};"
        f"SERVER={SERVER};"
        f"DATABASE={DATABASE};"
        f"UID={USERNAME};"
        f"PWD={PASSWORD};"
        "Encrypt=yes;"
        "TrustServerCertificate=yes;"
        "Connection Timeout=10;"
    )

    try:
        print("Connecting to StockScan database...")

        connection = pyodbc.connect(connection_string)

        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                DB_NAME() AS DatabaseName,
                COUNT(*) AS TotalProducts
            FROM dbo.Products
        """)

        result = cursor.fetchone()

        print("\nConnection successful!")
        print(f"Database: {result.DatabaseName}")
        print(f"Products: {result.TotalProducts}")

        cursor.close()
        connection.close()

    except pyodbc.Error as error:
        print("\nDatabase connection failed!")
        print(f"Error: {error}")

    except Exception as error:
        print(f"\nUnexpected error: {error}")


if __name__ == "__main__":
    test_connection()
