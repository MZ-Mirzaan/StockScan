
import requests


API_URL = "https://world.openfoodfacts.org/api/v3/product/{}"

HEADERS = {
    "User-Agent": "StockScan/1.0 (Product Lookup Application)"
}


def find_external_product(barcode):
    url = API_URL.format(barcode)

    try:
        response = requests.get(
            url,
            headers=HEADERS,
            params={
                "fields": (
                    "code,product_name,product_name_en,"
                    "brands,quantity,categories,"
                    "generic_name,image_url"
                )
            },
            timeout=12
        )

        response.raise_for_status()
        data = response.json()

        if data.get("status") != 1:
            return None

        product = data.get("product", {})

        name = (
            product.get("product_name")
            or product.get("product_name_en")
            or product.get("generic_name")
        )

        if not name:
            return None

        return {
            "barcode": data.get("code", barcode),
            "name": name,
            "brand": product.get("brands"),
            "quantity": product.get("quantity"),
            "categories": product.get("categories"),
            "description": product.get("generic_name"),
            "image": product.get("image_url"),
            "source": "open_food_facts"
        }

    except requests.RequestException as error:
        raise RuntimeError(
            f"External product service unavailable: {error}"
        ) from error
