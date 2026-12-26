import os 
import requests

ORDERS_URL = os.getenv("ORDERS_SERVICE_URL")
ORDERS_PATH = f"{ORDERS_URL}/orders"

def get_order(order_id):
    response = requests.get(f"{ORDERS_PATH}/{order_id}", timeout=5)
    if response.status_code == 404:
        return None
    response.raise_for_status()
    return response.json()

def send_result(order_id, status):
    try:
        response = requests.post(
            f"{ORDERS_PATH}/{order_id}/payment-result",
            json={"payment_status": status},
            timeout=5
        )
        return response.status_code == 200
    except requests.RequestException:
        return False