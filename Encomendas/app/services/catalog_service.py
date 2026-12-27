import requests


def check_stock(product_id, size, quantity, catalog_url):

    try:
        response = requests.get(
            f"{catalog_url}/products/{product_id}/stock",
            params={
                "size": size,
                "quantity": quantity
            },
            timeout=5
        )

        if response.status_code == 200:
            data = response.json()

            if data.get("available") is True:
                return "available"

            return "insufficient_stock"

        if response.status_code == 404:
            return "product_not_found"

        return "catalog_error"

    except requests.RequestException:
        return "catalog_unavailable"

def descontar_stock(product_id, size, quantity, catalog_url):
    try:
        response = requests.patch(
            f"{catalog_url}/products/{product_id}/stock",
            json={"size": size, "quantity": quantity},
            timeout=5
        )
        return response.status_code == 200
    except requests.RequestException:
        return False
