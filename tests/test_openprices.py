import unittest
from unittest.mock import Mock, patch
from app.openprices import find_uk_prices

class OpenPricesTests(unittest.TestCase):
    @patch("app.openprices.requests.get")
    def test_filters_to_gbp_and_uk(self, mocked_get):
        response = Mock()
        response.json.return_value = {"results": [
            {"price": 1.25, "currency": "GBP", "date": "2026-11-20",
             "location": {"osm_address_country_code": "gb", "osm_name": "Example Store", "osm_address_city": "London"}},
            {"price": 2, "currency": "EUR", "location": {"osm_address_country_code": "gb"}},
            {"price": 3, "currency": "GBP", "location": {"osm_address_country_code": "fr"}},
        ]}
        mocked_get.return_value = response
        result = find_uk_prices("1234567890123")
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["price"], 1.25)
        self.assertEqual(result[0]["location"], "Example Store, London")

    @patch("app.openprices.requests.get")
    def test_empty_result(self, mocked_get):
        response = Mock()
        response.json.return_value = {"results": []}
        mocked_get.return_value = response
        self.assertEqual(find_uk_prices("0000000000000"), [])

if __name__ == "__main__":
    unittest.main()
