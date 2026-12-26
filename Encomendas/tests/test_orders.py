import unittest
from unittest.mock import patch

from app import create_app


class TestOrders(unittest.TestCase):

    def setUp(self):
        self.app = create_app()
        self.client = self.app.test_client()

        # Limpar encomendas entre testes
        from app.routes.orders import orders
        orders.clear()

        self.catalog_patcher = patch.dict(
            "os.environ",
            {"CATALOG_SERVICE_URL": "http://localhost:5001"}
        )
        self.catalog_patcher.start()

    def tearDown(self):
        self.catalog_patcher.stop()

    @patch("app.routes.orders.check_stock")
    def test_create_order_with_stock(self, mock_stock):

        mock_stock.return_value = "available"

        response = self.client.post(
            "/orders",
            json={
                "user_id": 15,
                "product_id": 8,
                "size": 42,
                "quantity": 1
            }
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(
            response.json["order"]["status"],
            "pending"
        )

    @patch("app.routes.orders.check_stock")
    def test_create_order_without_stock(self, mock_stock):

        mock_stock.return_value = "insufficient_stock"

        response = self.client.post(
            "/orders",
            json={
                "user_id": 15,
                "product_id": 8,
                "size": 42,
                "quantity": 1
            }
        )

        self.assertEqual(response.status_code, 409)

    @patch("app.routes.orders.check_stock")
    def test_create_order_catalog_unavailable(self, mock_stock):

        mock_stock.return_value = "catalog_unavailable"

        response = self.client.post(
            "/orders",
            json={
                "user_id": 15,
                "product_id": 8,
                "size": 42,
                "quantity": 1
            }
        )

        self.assertEqual(response.status_code, 503)


if __name__ == "__main__":
    unittest.main()
