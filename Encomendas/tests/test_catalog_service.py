import requests
import unittest
from unittest.mock import patch, Mock

from app.services.catalog_service import check_stock


class TestCatalogService(unittest.TestCase):

    @patch("app.services.catalog_service.requests.get")
    def test_stock_available(self, mock_get):

        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "available": True
        }

        mock_get.return_value = mock_response

        result = check_stock(8, 42, 1, "http://localhost:5001")

        self.assertEqual(result, "available")

    @patch("app.services.catalog_service.requests.get")
    def test_insufficient_stock(self, mock_get):

        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "available": False
        }

        mock_get.return_value = mock_response

        result = check_stock(8, 42, 1, "http://localhost:5001")

        self.assertEqual(result, "insufficient_stock")

    @patch("app.services.catalog_service.requests.get")
    def test_catalog_unavailable(self, mock_get):

        mock_get.side_effect = requests.ConnectionError("Connection error")

        result = check_stock(8, 42, 1, "http://localhost:5001")

        self.assertEqual(result, "catalog_unavailable")


if __name__ == "__main__":
    unittest.main()
